// nHapi runner: dotnet nhapi-runner.dll <cases.jsonl> <out.jsonl>
// Documented API (https://github.com/nHapiNET/nHapi): new PipeParser().Parse(text) -> IMessage (NHapi.Model.V251 /
// V28, chosen by MSH-12); segments are collected in document order by walking IGroup.Names / GetAll(name);
// ISegment.GetField(n, rep) and Terser.GetPrimitive(type, component, subcomponent).Value read a value (the parser
// decodes escape sequences); parser.Encode(message) re-encodes.
using System.Text;
using System.Text.Json;
using System.Text.Json.Nodes;
using NHapi.Base.Model;
using NHapi.Base.Parser;
using NHapi.Base.Util;

static void Walk(IGroup g, List<ISegment> outp)
{
    foreach (var name in g.Names)
        foreach (var s in g.GetAll(name))
        {
            if (s is ISegment seg) outp.Add(seg);
            else if (s is IGroup gg) Walk(gg, outp);
        }
}

static string Get(List<ISegment> segs, JsonObject p)
{
    string seg = (string)p["seg"];
    int occ = (int)p["occ"], field = (int)p["field"], rep = (int)p["rep"], comp = (int)p["comp"], sub = (int)p["sub"];
    ISegment s = null;
    int n = 0;
    foreach (var x in segs)
        if (x.GetStructureName() == seg && ++n == occ) { s = x; break; }
    if (s == null) return null;
    if (field > s.NumFields()) return "";
    var reps = s.GetField(field);
    if (rep > reps.Length) return "";
    var prim = Terser.GetPrimitive(reps[rep - 1], comp, sub);
    return prim.Value ?? "";
}

var parser = new PipeParser();
var opts = new JsonSerializerOptions { Encoder = System.Text.Encodings.Web.JavaScriptEncoder.UnsafeRelaxedJsonEscaping };
using var input = new StreamReader(args[0], new UTF8Encoding(false));
using var output = new StreamWriter(args[1], false, new UTF8Encoding(false));
string line;
while ((line = input.ReadLine()) != null)
{
    if (string.IsNullOrWhiteSpace(line)) continue;
    var c = JsonNode.Parse(line).AsObject();
    var rec = new JsonObject { ["id"] = (string)c["id"], ["runner"] = "nhapi" };
    var values = new JsonObject();
    var errs = new JsonObject();
    var sw = System.Diagnostics.Stopwatch.StartNew();
    var task = Task.Run(() =>
    {
        IMessage m;
        try { m = parser.Parse((string)c["message"]); }
        catch (Exception e)
        {
            rec["ok"] = false; rec["phase"] = "parse"; rec["error"] = e.GetType().Name + ": " + e.Message;
            return;
        }
        rec["ok"] = true;
        var segs = new List<ISegment>();
        Walk(m, segs);
        foreach (var pe in c["paths"].AsArray())
        {
            var p = pe.AsObject();
            string path = (string)p["path"];
            try { var v = Get(segs, p); values[path] = v == null ? null : JsonValue.Create(v); }
            catch (Exception e) { values[path] = null; errs[path] = e.GetType().Name + ": " + e.Message; }
        }
        try { rec["roundtrip"] = parser.Encode(m); }
        catch (Exception e) { rec["phase"] = "encode"; rec["error"] = e.GetType().Name + ": " + e.Message; }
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
