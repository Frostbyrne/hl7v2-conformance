// FastHL7 runner: dotnet fasthl7-runner.dll <cases.jsonl> <out.jsonl>
// Documented API (https://github.com/wokket/FastHL7 readme.md, AGENTS.md, docs/design-notes.md, version 11.0.0):
//   new Message(text) (no validation; "focused on reading messages, not building/writing them");
//   message.Query("SEG(occ).field(rep).comp.sub") returns the raw span; segment repeats, field repeats, components
//   and subcomponents are 1-based, field n is the HL7 sequence number; "MSH.1" is the field separator and "MSH.2" the
//   encoding characters (whole-field queries, per the library's QueryTests);
//   value.Unescape(message.Delimiters) decodes \F\ \S\ \T\ \R\ \E\ \Xhh..\ and \.br\ (to Environment.NewLine),
//   documented to leave \H\ \N\ \Z..\ unchanged and not to handle \C..\ \M..\.
// Missing segments: GetSegment returns an empty Segment (-> null here). Out-of-range field/repeat/component indexes
// throw ArgumentOutOfRangeException (documented); recorded as null with the exception in path_errors (null = absent).
// There is no encoder and no public accessor for the message text, so the round trip is reported as unsupported.
using System.Text;
using System.Text.Json;
using System.Text.Json.Nodes;
using FastHl7;

static string Get(string text, JsonObject p)
{
    var m = new Message(text);
    string seg = (string)p["seg"];
    int occ = (int)p["occ"], field = (int)p["field"], rep = (int)p["rep"], comp = (int)p["comp"], sub = (int)p["sub"];
    var s = m.GetSegment($"{seg}({occ})");
    if (!s.HasValue) return null;
    if (seg == "MSH" && field <= 2)
        return m.Query($"MSH({occ}).{field}").ToString();  // MSH-1 / MSH-2: special whole-field values, not unescaped
    var raw = m.Query($"{seg}({occ}).{field}({rep}).{comp}.{sub}");
    return raw.Unescape(m.Delimiters).ToString();
}

var opts = new JsonSerializerOptions { Encoder = System.Text.Encodings.Web.JavaScriptEncoder.UnsafeRelaxedJsonEscaping };
using var input = new StreamReader(args[0], new UTF8Encoding(false));
using var output = new StreamWriter(args[1], false, new UTF8Encoding(false));
string line;
while ((line = input.ReadLine()) != null)
{
    if (string.IsNullOrWhiteSpace(line)) continue;
    var c = JsonNode.Parse(line).AsObject();
    var rec = new JsonObject { ["id"] = (string)c["id"], ["runner"] = Environment.GetEnvironmentVariable("FASTHL7_RUNNER_NAME") ?? "fasthl7", ["roundtrip_unsupported"] = true };
    var values = new JsonObject();
    var errs = new JsonObject();
    string text = (string)c["message"];
    var sw = System.Diagnostics.Stopwatch.StartNew();
    var task = Task.Run(() =>
    {
        try { _ = new Message(text); }  // the constructor reads the delimiters from MSH (the only parse-time check)
        catch (Exception e)
        {
            rec["ok"] = false; rec["phase"] = "parse"; rec["error"] = e.GetType().Name + ": " + e.Message;
            return;
        }
        rec["ok"] = true;
        foreach (var pe in c["paths"].AsArray())
        {
            var p = pe.AsObject();
            string path = (string)p["path"];
            try { var v = Get(text, p); values[path] = v == null ? null : JsonValue.Create(v); }
            catch (Exception e) { values[path] = null; errs[path] = e.GetType().Name + ": " + e.Message; }
        }
    });
    if (!task.Wait(TimeSpan.FromSeconds(20)))
    {
        rec["ok"] = false; rec["phase"] = "timeout"; rec["error"] = "case timeout (20 s)";
    }
    else if (task.IsFaulted)
    {
        rec["ok"] = false; rec["phase"] = "runner"; rec["error"] = task.Exception?.InnerException?.ToString();
    }
    rec["values"] = values;
    rec["path_errors"] = errs;
    rec["ms"] = sw.Elapsed.TotalMilliseconds;
    output.WriteLine(rec.ToJsonString(opts));
}
output.Flush();
Environment.Exit(0);
