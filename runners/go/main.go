// lenaten/hl7 runner: gorunner <cases.jsonl> <out.jsonl>
// Documented API (https://pkg.go.dev/github.com/lenaten/hl7): hl7.NewMessage(bytes).Parse(); Message.AllSegments(name);
// Segment.AllFields(n) (all repetitions of field n); Field.Component(i) and Component.SubComponent(i) (0-based,
// "Components and Subcomponents are 0 based indexes"). The library has no unescape function, so values are the raw
// text, and no encoder for a parsed message (Message.Value is the input bytes; Marshal fills a tagged struct), so the
// round trip is reported as unsupported.
package main

import (
	"bufio"
	"encoding/json"
	"fmt"
	"os"
	"time"

	"github.com/lenaten/hl7"
)

type pathT struct {
	Path  string `json:"path"`
	Seg   string `json:"seg"`
	Occ   int    `json:"occ"`
	Field int    `json:"field"`
	Rep   int    `json:"rep"`
	Comp  int    `json:"comp"`
	Sub   int    `json:"sub"`
}

type caseT struct {
	ID      string  `json:"id"`
	Message string  `json:"message"`
	Paths   []pathT `json:"paths"`
}

func get(m *hl7.Message, p pathT) (v *string, err error) {
	defer func() {
		if r := recover(); r != nil {
			err = fmt.Errorf("panic: %v", r)
		}
	}()
	empty := ""
	segs, e := m.AllSegments(p.Seg)
	if e != nil || len(segs) < p.Occ {
		return nil, nil
	}
	s := segs[p.Occ-1]
	reps, e := s.AllFields(p.Field)
	if e != nil || len(reps) < p.Rep {
		return &empty, nil
	}
	f := reps[p.Rep-1]
	c, e := f.Component(p.Comp - 1)
	if e != nil {
		return &empty, nil
	}
	sc, e := c.SubComponent(p.Sub - 1)
	if e != nil {
		return &empty, nil
	}
	out := string(sc.Value)
	return &out, nil
}

func main() {
	in, err := os.Open(os.Args[1])
	if err != nil {
		panic(err)
	}
	outF, err := os.Create(os.Args[2])
	if err != nil {
		panic(err)
	}
	w := bufio.NewWriter(outF)
	sc := bufio.NewScanner(in)
	sc.Buffer(make([]byte, 1<<20), 64<<20)
	for sc.Scan() {
		var c caseT
		if err := json.Unmarshal(sc.Bytes(), &c); err != nil {
			panic(err)
		}
		rec := map[string]any{"id": c.ID, "runner": "lenaten-hl7", "roundtrip_unsupported": true}
		values := map[string]any{}
		perr := map[string]string{}
		t0 := time.Now()
		func() {
			defer func() {
				if r := recover(); r != nil {
					rec["ok"] = false
					rec["phase"] = "parse"
					rec["error"] = fmt.Sprintf("panic: %v", r)
				}
			}()
			m := hl7.NewMessage([]byte(c.Message))
			if err := m.Parse(); err != nil {
				rec["ok"] = false
				rec["phase"] = "parse"
				rec["error"] = err.Error()
				return
			}
			rec["ok"] = true
			for _, p := range c.Paths {
				v, err := get(m, p)
				if err != nil {
					values[p.Path] = nil
					perr[p.Path] = err.Error()
				} else if v == nil {
					values[p.Path] = nil
				} else {
					values[p.Path] = *v
				}
			}
		}()
		rec["values"] = values
		rec["path_errors"] = perr
		rec["ms"] = float64(time.Since(t0).Microseconds()) / 1000
		b, _ := json.Marshal(rec)
		w.Write(b)
		w.WriteString("\n")
	}
	if err := sc.Err(); err != nil {
		panic(err)
	}
	w.Flush()
	outF.Close()
}
