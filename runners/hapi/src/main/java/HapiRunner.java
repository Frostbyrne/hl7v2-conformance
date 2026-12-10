// HAPI v2 runner: java -cp ... HapiRunner <cases.jsonl> <out.jsonl>
// Documented API (https://hapifhir.github.io/hapi-hl7v2/): HapiContext.getPipeParser().parse(text) -> Message
// (structures hapi-structures-v251 / -v28, chosen by MSH-12); segments are collected in document order by walking
// Group.getNames()/getAll(); Segment.getField(n, rep) and Terser.getPrimitive(type, component, subcomponent)
// .getValue() read a value (PipeParser decodes escape sequences on parse); parser.encode(message) re-encodes.
// Validation is switched off (ValidationContextFactory.noValidation()): the corpus tests encoding, not data types.
import ca.uhn.hl7v2.DefaultHapiContext;
import ca.uhn.hl7v2.HapiContext;
import ca.uhn.hl7v2.model.*;
import ca.uhn.hl7v2.parser.PipeParser;
import ca.uhn.hl7v2.util.Terser;
import ca.uhn.hl7v2.validation.impl.ValidationContextFactory;
import com.google.gson.*;

import java.io.*;
import java.nio.charset.StandardCharsets;
import java.util.*;
import java.util.concurrent.*;

public class HapiRunner {
    static void walk(Group g, List<Segment> out) throws Exception {
        for (String name : g.getNames()) {
            for (Structure s : g.getAll(name)) {
                if (s instanceof Segment seg) out.add(seg);
                else if (s instanceof Group gg) walk(gg, out);
            }
        }
    }

    static String get(List<Segment> segs, JsonObject p) throws Exception {
        String seg = p.get("seg").getAsString();
        int occ = p.get("occ").getAsInt(), field = p.get("field").getAsInt(), rep = p.get("rep").getAsInt();
        int comp = p.get("comp").getAsInt(), sub = p.get("sub").getAsInt();
        Segment s = null;
        int n = 0;
        for (Segment x : segs) {
            if (x.getName().equals(seg) && ++n == occ) { s = x; break; }
        }
        if (s == null) return null;
        if (field > s.numFields()) return "";
        Type[] reps = s.getField(field);
        if (rep > reps.length) return "";
        Type t = reps[rep - 1];
        Primitive prim = Terser.getPrimitive(t, comp, sub);
        String v = prim.getValue();
        return v == null ? "" : v;
    }

    public static void main(String[] args) throws Exception {
        HapiContext ctx = new DefaultHapiContext();
        ctx.setValidationContext(ValidationContextFactory.noValidation());
        PipeParser parser = ctx.getPipeParser();
        Gson gson = new GsonBuilder().disableHtmlEscaping().serializeNulls().create();
        ExecutorService ex = Executors.newSingleThreadExecutor(r -> { Thread t = new Thread(r); t.setDaemon(true); return t; });
        try (BufferedReader in = new BufferedReader(new InputStreamReader(new FileInputStream(args[0]), StandardCharsets.UTF_8));
             Writer out = new BufferedWriter(new OutputStreamWriter(new FileOutputStream(args[1]), StandardCharsets.UTF_8))) {
            String line;
            while ((line = in.readLine()) != null) {
                if (line.isBlank()) continue;
                JsonObject c = JsonParser.parseString(line).getAsJsonObject();
                JsonObject rec = new JsonObject();
                rec.addProperty("id", c.get("id").getAsString());
                rec.addProperty("runner", "hapi");
                long t0 = System.nanoTime();
                Future<?> f = ex.submit(() -> {
                    JsonObject values = new JsonObject(), errs = new JsonObject();
                    rec.add("values", values);
                    rec.add("path_errors", errs);
                    Message m;
                    try {
                        m = parser.parse(c.get("message").getAsString());
                    } catch (Throwable e) {
                        rec.addProperty("ok", false);
                        rec.addProperty("phase", "parse");
                        rec.addProperty("error", (e.getClass().getSimpleName() + ": " + e.getMessage()));
                        return null;
                    }
                    rec.addProperty("ok", true);
                    List<Segment> segs = new ArrayList<>();
                    try { walk(m, segs); } catch (Exception e) { throw new RuntimeException(e); }
                    for (JsonElement pe : c.getAsJsonArray("paths")) {
                        JsonObject p = pe.getAsJsonObject();
                        String path = p.get("path").getAsString();
                        try {
                            String v = get(segs, p);
                            if (v == null) values.add(path, JsonNull.INSTANCE); else values.addProperty(path, v);
                        } catch (Throwable e) {
                            values.add(path, JsonNull.INSTANCE);
                            errs.addProperty(path, e.getClass().getSimpleName() + ": " + e.getMessage());
                        }
                    }
                    try {
                        rec.addProperty("roundtrip", parser.encode(m));
                    } catch (Throwable e) {
                        rec.addProperty("phase", "encode");
                        rec.addProperty("error", e.getClass().getSimpleName() + ": " + e.getMessage());
                    }
                    return null;
                });
                try {
                    f.get(20, TimeUnit.SECONDS);
                } catch (TimeoutException e) {
                    f.cancel(true);
                    rec.addProperty("ok", false);
                    rec.addProperty("phase", "timeout");
                    rec.addProperty("error", "case timeout (20 s)");
                    ex = Executors.newSingleThreadExecutor(r -> { Thread t = new Thread(r); t.setDaemon(true); return t; });
                } catch (ExecutionException e) {
                    rec.addProperty("ok", false);
                    rec.addProperty("phase", "runner");
                    rec.addProperty("error", String.valueOf(e.getCause()));
                }
                rec.addProperty("ms", (System.nanoTime() - t0) / 1e6);
                out.write(gson.toJson(rec));
                out.write("\n");
            }
        }
        System.exit(0);
    }
}
