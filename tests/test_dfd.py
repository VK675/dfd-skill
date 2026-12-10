"""Run: python3 -m unittest discover -s tests   (from the skill folder)"""
import base64, contextlib, io, json, os, re, subprocess, sys, tempfile, unittest, urllib.parse, zlib

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "scripts"))
import dfd  # noqa: E402
import dfd_i18n  # noqa: E402

EX = os.path.join(ROOT, "examples")

def codes(m):
    return [(i["severity"], i["code"]) for i in dfd.check(m)]

def base_model():
    return dfd.load(os.path.join(EX, "biblioteca.json"))

class CleanExamples(unittest.TestCase):
    def test_examples_have_no_errors_or_warnings(self):
        for name in ("biblioteca.json", "webshop.json"):
            m = dfd.load(os.path.join(EX, name))
            bad = [c for c in codes(m) if c[0] != "info"]
            self.assertEqual(bad, [], name)

class Rules(unittest.TestCase):
    def setUp(self):
        self.m = base_model()
        self.l1 = self.m["diagrams"][1]["flows"]

    def add(self, a, b, n, level=1):
        self.m["diagrams"][level]["flows"].append({"from": a, "to": b, "name": n})

    def test_entity_to_entity(self):
        self.add("DIR", "BIB", "Ordem"); self.assertIn(("error", "R01"), codes(self.m))

    def test_entity_to_store(self):
        self.add("LEI", "D2", "Morada"); self.assertIn(("error", "R02"), codes(self.m))

    def test_store_to_store(self):
        self.add("D3", "D4", "Cópia"); self.assertIn(("error", "R03"), codes(self.m))

    def test_unnamed_flow(self):
        self.add("BIB", "1", ""); self.assertIn(("error", "R04"), codes(self.m))

    def test_black_hole(self):
        self.m["diagrams"][1]["flows"] = [f for f in self.l1 if f["from"] != "6"]
        self.assertIn(("error", "R06"), codes(self.m))

    def test_store_on_context(self):
        self.add("0", "D1", "x", level=0); self.assertIn(("error", "R10"), codes(self.m))

    def test_numbering(self):
        self.m["diagrams"][2]["processes"]["2.9.1"] = "Emprestar"
        self.assertIn(("error", "R12"), codes(self.m))

    def test_missing_parent_flow(self):
        self.m["diagrams"][1]["flows"] = [f for f in self.l1 if f["name"] != "Relatório mensal"]
        self.assertIn(("error", "B01"), codes(self.m))

    def test_new_external_flow_in_child(self):
        self.add("DIR", "2.3", "Autorização", level=2); self.assertIn(("error", "B02"), codes(self.m))

    def test_split_needs_dictionary(self):
        del self.m["dictionary"]["Pedido de empréstimo"]
        c = codes(self.m)
        self.assertIn(("error", "B01"), c); self.assertIn(("error", "B03"), c)

    def test_shared_store_must_show_in_parent(self):
        self.add("2.3", "D4", "Reserva cumprida", level=2); self.assertIn(("error", "B05"), codes(self.m))

    def test_empty_dictionary_warns(self):
        self.m["dictionary"] = {}; self.assertIn(("warn", "D00"), codes(self.m))

    def test_signal_flow(self):
        self.add("2.1", "2.3", "OK", level=2); self.assertIn(("info", "N08"), codes(self.m))

    def test_vague_system_name(self):
        self.m["diagrams"][0]["processes"]["0"] = "SI"; self.assertIn(("info", "N06"), codes(self.m))

class DrawioRoundTrip(unittest.TestCase):
    def roundtrip(self, xml_text, compress=False):
        if compress:   # draw.io's compressed page format
            import re
            def pack(mo):
                raw = urllib.parse.quote(mo.group(1), safe="")
                z = zlib.compressobj(9, zlib.DEFLATED, -15)
                return ">" + base64.b64encode(z.compress(raw.encode()) + z.flush()).decode() + "</diagram>"
            xml_text = re.sub(r">(<mxGraphModel.*?</mxGraphModel>)</diagram>", pack, xml_text, flags=re.S)
        with tempfile.NamedTemporaryFile("w", suffix=".drawio", delete=False, encoding="utf-8") as f:
            f.write(xml_text); path = f.name
        try:
            m, notes = dfd.import_drawio([path])
        finally:
            os.unlink(path)
        return m, notes

    def test_generated_file_reimports_with_same_flows(self):
        src = base_model()
        for compress in (False, True):
            m, notes = self.roundtrip(dfd.to_drawio(src), compress)
            self.assertEqual(len(m["diagrams"]), 3)
            got = sorted(f["name"] for f in m["diagrams"][1]["flows"])
            self.assertEqual(got, sorted(f["name"] for f in src["diagrams"][1]["flows"]))
            self.assertEqual(notes, [])

    def test_loose_label_and_dangling_arrow(self):
        xml = """<mxfile><diagram name="Page-1"><mxGraphModel><root><mxCell id="0"/><mxCell id="1" parent="0"/>
<mxCell id="s" value="Loja" style="ellipse;" vertex="1" parent="1"><mxGeometry x="300" y="100" width="120" height="120" as="geometry"/></mxCell>
<mxCell id="c" value="Cliente" style="rounded=0;" vertex="1" parent="1"><mxGeometry x="0" y="130" width="120" height="60" as="geometry"/></mxCell>
<mxCell id="p" value="Produção" style="rounded=0;" vertex="1" parent="1"><mxGeometry x="300" y="400" width="120" height="60" as="geometry"/></mxCell>
<mxCell id="e1" style="endArrow=block;" edge="1" parent="1" source="c" target="s"><mxGeometry relative="1" as="geometry"/></mxCell>
<mxCell id="t1" value="Pedido" style="text;strokeColor=none;fillColor=none;" vertex="1" parent="1"><mxGeometry x="160" y="140" width="80" height="20" as="geometry"/></mxCell>
<mxCell id="e2" value="Lista" style="endArrow=block;" edge="1" parent="1" source="s"><mxGeometry relative="1" as="geometry"><mxPoint x="360" y="395" as="targetPoint"/></mxGeometry></mxCell>
</root></mxGraphModel></diagram></mxfile>"""
        m, notes = self.roundtrip(xml)
        flows = {(f["from"], f["to"], f["name"]) for f in m["diagrams"][0]["flows"]}
        self.assertIn(("E1", "0", "Pedido"), flows)
        self.assertIn(("0", "E2", "Lista"), flows)
        joined = " ".join(notes)
        self.assertIn("loose text box", joined); self.assertIn("not connected", joined); self.assertIn("Produção", joined)

class ContextLabels(unittest.TestCase):
    """The context page is laid out by the skill (no saved positions): every arrow is straight and every label sits
    on its own arrow, so no label can read as another flow's (see references/visual.md)."""
    def test_context_is_straight_and_labels_are_attached(self):
        m = base_model(); d = m["diagrams"][0]
        d.pop("positions", None)
        dfd.to_drawio(m)                                           # fills d["_metrics"]
        mt = d["_metrics"]
        self.assertEqual(mt["labels_detached"], 0)
        self.assertEqual(mt["labels_on_other_lines"], 0)
        self.assertEqual(mt["label_overlaps"], 0)
        self.assertEqual(mt["crossings"], 0)
        self.assertEqual(mt["lines_through_shapes"], 0)

class ManualLayout(unittest.TestCase):
    def test_positions_copies_and_label_at(self):
        m = base_model()
        d = m["diagrams"][2]
        d["positions"] = {"2.1": [300, 100], "2.2": [300, 400], "2.3": [700, 250], "LEI": [40, 100], "LEI#1": [40, 400],
                          "D1": [500, 600], "D2": [500, 20], "D3": [900, 500]}
        d["flows"][0] = {**d["flows"][0], "label_at": -0.5} if isinstance(d["flows"][0], dict) else \
            {"from": d["flows"][0][0], "to": d["flows"][0][1], "name": d["flows"][0][2], "label_at": -0.5}
        xml = dfd.to_drawio(m).split("<diagram ")[3]
        self.assertIn('x="40" y="400"', xml)                      # the copy is placed where asked
        self.assertIn("Leitor *", xml)                            # and marked
        self.assertIn("labels_detached", d["_metrics"])             # a saved label_at is only a preference
        flows = dfd.pin_copies(m, d)
        to_22 = next(f for f in flows if f["to"] == "2.2" and f["name"] == "Cota do livro")
        self.assertEqual(to_22["from"], "LEI#1")                  # nearest copy wins

    def test_missing_position_is_reported(self):
        m = base_model(); m["diagrams"][2]["positions"] = {"2.1": [0, 0]}
        with self.assertRaises(SystemExit):
            dfd.to_drawio(m)

FIX = os.path.join(HERE, "fixtures")
TEACH_CODES = ["R01", "R02", "R03", "R04", "R05", "R06", "R07", "R08", "R09", "R10", "R11", "R12", "R13", "R14", "R15", "R16",
               "B01", "B02", "B03", "B04", "B05", "B06", "N01", "N02", "N03", "N04", "N05", "N06", "N07", "N08", "N09", "N10",
               "T01", "T02", "D00", "D01", "D02", "D03", "G01", "S01", "S02", "S03", "S05", "S06", "S07", "S09", "S10", "E01", "E02", "E03", "E04", "E05"]

class NonLatin(unittest.TestCase):
    """Regression: norm() used to drop every non-ASCII letter, so all Russian names compared equal."""
    def setUp(self):
        self.m = dfd.load(os.path.join(FIX, "clinic_dense.json"))

    def test_russian_clean_model_has_no_false_warnings(self):
        bad = [c for c in codes(self.m) if c[0] != "info"]
        self.assertEqual(bad, [])

    def test_russian_balancing_still_detects_a_missing_flow(self):
        l1 = self.m["diagrams"][1]["flows"]
        l1[:] = [f for f in l1 if f["name"] != "Отчёт о загрузке"]
        self.assertTrue(any(c[1].startswith("B") for c in codes(self.m)))

    def test_norm_keeps_scripts_and_drops_accents(self):
        self.assertNotEqual(dfd.norm("Отменить запись"), dfd.norm("Провести приём"))
        self.assertEqual(dfd.norm("Devolução"), dfd.norm("devolucao"))

class Layout(unittest.TestCase):
    def test_arrange_keeps_trust_zones_clean(self):
        m = dfd.load(os.path.join(EX, "webshop.json"))
        m["diagrams"][1].pop("positions", None)
        pos, _, _ = dfd.arrange(m, 1, iters=6000, seed=1)
        met = dfd._metrics_for(m, 1, pos)
        self.assertEqual(met["zone_intruders"], 0)

    def test_rank_prefers_fewer_crossings_then_fewer_copies(self):
        a = {"crossings": 0, "lines_through_shapes": 0, "labels_on_shapes": 0, "label_overlaps": 0,
             "labels_on_other_lines": 5, "longest_flow": 400}
        b = dict(a, crossings=1, labels_on_other_lines=0)
        self.assertLess(dfd.layout_rank(a, {"X#1": [0, 0]}), dfd.layout_rank(b, {}))
        self.assertLess(dfd.layout_rank(a, {}), dfd.layout_rank(a, {"X#1": [0, 0]}))

    def test_no_copies_on_context_diagram(self):
        self.assertEqual(dfd.copy_candidates(base_model(), 0), [{}])

class OwnMethods(unittest.TestCase):
    def test_field_ledger_finds_a_field_from_nowhere(self):
        m = base_model()
        m["dictionary"]["Comprovativo de empréstimo"] += " + Multa"
        self.assertIn(("info", "G01"), codes(m))

    def test_field_ledger_accepts_calculated_fields(self):
        m = base_model()
        m["dictionary"]["Comprovativo de empréstimo"] += " + Multa"
        m["dictionary"]["Multa"] = "* calculado: dias de atraso x 0,10 *"
        self.assertNotIn(("info", "G01"), codes(m))

    def test_lineage_reaches_the_entity(self):
        _, res = dfd.lineage(base_model(), "Comprovativo de empréstimo")
        self.assertTrue(any("[enters from Bibliotecário]" in c for c in res[dfd.norm("Título")]))

    def test_lineage_reports_grey_hole(self):
        m = base_model(); m["dictionary"]["Exemplar disponível"] += " + Editora"
        _, res = dfd.lineage(m, "Exemplar disponível", "Editora")
        self.assertTrue(any("GREY HOLE" in c for c in res[dfd.norm("Editora")]))

    def test_story_break_is_found(self):
        m = base_model()
        m["stories"] = [{"name": "bad", "flows": ["Devolução", "Comprovativo de empréstimo"]}]
        rep, _, _ = dfd.check_stories(m)
        self.assertTrue(rep[0][1] and "break" in rep[0][1][0])

    def test_story_side_read_outside_step_and_context_level(self):
        m = base_model()
        m["stories"] = [
            {"name": "side read", "flows": ["Cota do livro", "Dados do exemplar", "Exemplar disponível"]},
            {"name": "outside step", "flows": ["Pedido de reserva", "Dados de livro", "Dados de livro"]},
            {"name": "context level", "flows": ["Pedido de reserva", "Aviso de disponibilidade"]},
            {"name": "context, decomposed process", "flows": ["Pedido de empréstimo", "Comprovativo de empréstimo"]}]
        rep, _, outside = dfd.check_stories(m)
        self.assertEqual([p for _, p in rep], [[], [], [], []])
        self.assertTrue(outside["outside step"])

    def test_examples_stories_pass(self):
        for name in ("biblioteca.json", "webshop.json"):
            rep, _, _ = dfd.check_stories(dfd.load(os.path.join(EX, name)))
            self.assertTrue(rep and all(not p for _, p in rep), name)

    def test_diff_reads_arrow_lines_numbers_and_suggests_near_matches(self):
        src = dfd.load(os.path.join(EX, "biblioteca.json")); src["diagrams"] = [src["diagrams"][1]]
        r = dfd.diff_models(src, {"_pairs": [["2.0", "Leitor", "Comprovativo de empréstimo"], ["7.0", "D2", "Dados do leitorr"]]})
        self.assertNotIn(("emprestar livro", "leitor", "comprovativo de emprestimo"), r["flows_only_in_first"])  # '2.0' resolved
        self.assertTrue(any("dados do leitorr" in v for v in r["near_matches"].values()))

    def test_diff_by_names(self):
        a = base_model(); b = base_model()
        b["diagrams"][1]["flows"] = [f for f in b["diagrams"][1]["flows"] if f["name"] != "Aviso de atraso"]
        r = dfd.diff_models(a, b)
        self.assertEqual(len(r["flows_only_in_first"]), 1)
        self.assertLess(r["flow_recall"], 1)

MUT = os.path.join(FIX, "mutations")
EXPECT = {  # planted mistake -> the code that must report it (mutations written by the independent critic, round 1)
    "01_entity_to_entity": "R01", "02_store_to_store": "R03", "03_entity_to_store": "R02", "04_unnamed_proc_entity": "R04",
    "05_black_hole": "R06", "06_miracle": "R05", "07_write_only_store": "R08", "08_unbalanced_child_renamed": "B03",
    "09_unbalanced_child_missing_output": "B01", "10_context_with_store": "R10", "11_process_noun_inventory": "N01",
    "12_process_noun_route_planner": "N01", "13_process_noun_order_management": "N01", "14_twelve_processes": "R11",
    "15_flow_named_data": "N07", "16_physical_names": "N09", "17_clock_entity": "T02", "18_grey_hole_by_dictionary": "G01",
    "20_id_both_entity_and_store": "S05", "21_self_loop": "R13", "22_flow_to_own_parent": "R14",
    "23_ref_parent_0_on_level0": "R14", "24_wrong_numbering": "R12", "25_duplicate_process_names": "N03",
    "26_control_flag_ok": "N08", "27_verb_flow_name": "N02", "28_unused_entity": "R16", "29_expands_missing": "S03",
    "30_two_decompositions_of_3": "S06", "31_new_entity_on_child": "B02", "32_cross_level_offpage": "R15",
    "33_reversed_direction_child": "B01", "34_parent_store_missing_on_child": "B04", "35_bundle_label": "N05",
    "36_flowchart_loop_flows": "N10", "37_empty_process_name": "N06", "38_unknown_id": "S01",
    "39_store_on_child_used_elsewhere_not_on_parent": "B05", "40_entity_name_as_process_name": "N01",
}

class Mutations(unittest.TestCase):
    def test_base_is_clean(self):
        bad = [c for c in codes(dfd.load(os.path.join(MUT, "base.json"))) if c[0] != "info"]
        self.assertEqual(bad, [])

    def test_every_planted_mistake_is_reported(self):
        for name, code in EXPECT.items():
            with self.subTest(name):
                got = {c for _, c in codes(dfd.load(os.path.join(MUT, name + ".json")))}
                self.assertIn(code, got)

    def test_duplicate_json_key_is_refused(self):
        with self.assertRaises(SystemExit):
            dfd.load(os.path.join(MUT, "19_dup_entity_id_jsonkey.json"))

class RoundTrip(unittest.TestCase):
    def test_engineer_drawio_round_trip_keeps_zones_tags_ids(self):
        with tempfile.TemporaryDirectory() as t:
            src = dfd.load(os.path.join(EX, "webshop.json"))
            path = os.path.join(t, "w.drawio")
            open(path, "w", encoding="utf-8").write(dfd.to_drawio(src))
            m, notes = dfd.import_drawio([path])
            self.assertEqual(m["lang"], "en"); self.assertEqual(m["notation"], "gane-sarson")
            self.assertEqual({b["name"] for b in m["boundaries"]}, {b["name"] for b in src["boundaries"]})
            self.assertIn("CUS", m["entities"])
            login = next(f for f in m["diagrams"][0]["flows"] if f["name"] == "Login")
            self.assertEqual(login.get("protocol"), "HTTPS")
            m["dictionary"] = src["dictionary"]
            self.assertEqual([c for c in codes(m) if c[0] == "error"], [])
            self.assertEqual(dfd.diff_models(src, m)["flow_recall"], 1.0)

    def test_threat_model_round_trip_keeps_free_ids(self):
        src = dfd.load(os.path.join(FIX, "eng_flat.json"))
        with tempfile.TemporaryDirectory() as t:
            path = os.path.join(t, "f.drawio")
            with open(path, "w", encoding="utf-8") as f: f.write(dfd.to_drawio(src))
            m, _ = dfd.import_drawio([path])
        self.assertEqual(m["diagrams"][0]["processes"], src["diagrams"][0]["processes"])
        self.assertEqual(dfd.diff_models(src, m)["flow_recall"], 1.0)

    def test_every_example_survives_the_round_trip(self):
        for name in ("biblioteca.json", "webshop.json", "support_agent.json"):
            src = dfd.load(os.path.join(EX, name))
            with tempfile.TemporaryDirectory() as t:
                path = os.path.join(t, "x.drawio")
                with open(path, "w", encoding="utf-8") as f: f.write(dfd.to_drawio(src))
                m, notes = dfd.import_drawio([path])
            with self.subTest(name):
                self.assertEqual(dfd.diff_models(src, m)["flow_recall"], 1.0)
                self.assertEqual([c for c in codes(m) if c[0] == "error"], [])

    def test_sync_reads_moved_shape(self):
        with tempfile.TemporaryDirectory() as t:
            raw = json.load(open(os.path.join(EX, "webshop.json"), encoding="utf-8"))
            path = os.path.join(t, "w.drawio")
            xml = dfd.to_drawio(dfd.load(os.path.join(EX, "webshop.json")))
            import re as _re
            xml = _re.sub(r'(dfdId=WH;dfdKind=entity;" vertex="1" parent="1"><mxGeometry x=")\d+', r"\g<1>1500", xml)
            open(path, "w", encoding="utf-8").write(xml)
            pos, _ = dfd.sync_positions(raw, path)
            self.assertEqual(pos[1]["WH"][0], 1500)

    def test_import_detects_russian(self):
        with tempfile.TemporaryDirectory() as t:
            path = os.path.join(t, "c.drawio")
            open(path, "w", encoding="utf-8").write(dfd.to_drawio(dfd.load(os.path.join(FIX, "clinic_dense.json"))))
            m, _ = dfd.import_drawio([path])
            self.assertEqual(m["lang"], "ru")
            self.assertNotIn(("info", "N01"), codes(m))

class Engineer(unittest.TestCase):
    def test_flat_threat_model_has_no_levelling_errors(self):
        m = dfd.load(os.path.join(FIX, "eng_flat.json"))
        got = {c for s_, c in codes(m) if s_ in ("error", "warn")}
        self.assertEqual(got, {"E01"})
        self.assertEqual(dfd.disp_pid("api"), "api")

    def test_plaintext_pii_across_boundary_is_an_error_unless_accepted(self):
        m = dfd.load(os.path.join(EX, "webshop.json"))
        for d in m["diagrams"][:2]:                  # the recorded risk is inherited: the context flow it comes from loses it too
            for f in d["flows"]:
                if f["name"] == "Order confirmation": f.pop("accepted_risk", None)
        self.assertIn(("error", "E02"), codes(m))

    def test_ai_agent_taint_path_and_llm_candidates(self):
        m = dfd.load(os.path.join(EX, "support_agent.json"))
        self.assertIn(("warn", "E04"), codes(m))
        txt = dfd.to_stride(m)
        for k in ("LLM01 direct prompt injection from Customer", "LLM06 excessive agency", "provider retention", "LLM08"):
            self.assertIn(k, txt)
        for f in m["diagrams"][0]["flows"]:
            if f["name"] == "Plan change request": f["human_approval"] = True
        self.assertNotIn(("warn", "E04"), codes(m))

    def test_agent_appending_to_audit_log_is_not_excessive_agency(self):
        m = dfd.load(os.path.join(EX, "support_agent.json"))
        m["diagrams"][0]["flows"].append({"from": "agent", "to": "LOG", "name": "Action record"})
        msgs = " ".join(i["message"] for i in dfd.check(m) if i["code"] == "E04")
        self.assertNotIn("Action record", msgs)

    def test_all_flows_lists_internal_flows(self):
        m = dfd.load(os.path.join(EX, "support_agent.json"))
        row = "Answer customer → Change billing plan: Plan change request"
        self.assertNotIn(row, dfd.to_stride(m))
        self.assertIn(row, dfd.to_stride(m, all_flows=True))

    def test_plaintext_protocols_and_auth_none(self):
        m = dfd.load(os.path.join(EX, "webshop.json"))
        f = next(f for f in m["diagrams"][1]["flows"] if f["name"] == "Order")
        f["protocol"] = "HTTP"
        self.assertIn(("error", "E05"), codes(m))
        txt = dfd.to_stride(m)
        self.assertIn("readable in transit (plaintext, HTTP)", txt)
        self.assertIn("anyone can pretend to be Customer (auth: none (public))", txt)

    def test_stride_uses_inherited_zone_and_gives_candidates(self):
        txt = dfd.to_stride(dfd.load(os.path.join(EX, "webshop.json")))
        self.assertIn("| 2.0 Take order | process | Shop backend |", txt)
        self.assertIn("I: readable in transit (plaintext)", txt)
        self.assertEqual(txt.count("Registration [PII"), 1)          # parent and child flow not both listed

class HouseRules(unittest.TestCase):
    def tearDown(self):
        dfd.NUMBERING["style"] = "1.0"

    def test_rules_turn_codes_off_and_change_numbering(self):
        m = dfd.load(os.path.join(MUT, "10_context_with_store.json"))
        self.assertIn(("error", "R10"), codes(m))
        m["rules"] = {"stores_on_context": True, "severity": {"N01": "off"}}
        self.assertNotIn(("error", "R10"), codes(m))
        dfd.apply_rules(m)
        dfd.NUMBERING["style"] = "P1"
        self.assertEqual(dfd.disp_pid("2"), "P2")

    def test_name_store_flows_makes_unnamed_store_flow_an_error(self):
        m = base_model()
        m["diagrams"][1]["flows"].append({"from": "6", "to": "D4", "name": ""})
        self.assertNotIn(("error", "R04"), codes(m))
        m["rules"] = {"name_store_flows": True}
        self.assertIn(("error", "R04"), codes(m))

    def test_shipped_rule_files_load(self):
        for f in os.listdir(os.path.join(ROOT, "rules")):
            dfd.apply_rules(base_model(), os.path.join(ROOT, "rules", f))

class Robustness(unittest.TestCase):
    def test_blank_png_is_detected(self):
        import struct, zlib
        sys.path.insert(0, os.path.join(ROOT, "scripts")); import preview
        def png(rows, w):
            def ch(t, d): return struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d))
            return (b"\x89PNG\r\n\x1a\n" + ch(b"IHDR", struct.pack(">IIBBBBB", w, len(rows), 8, 2, 0, 0, 0))
                    + ch(b"IDAT", zlib.compress(b"".join(rows))) + ch(b"IEND", b""))
        with tempfile.TemporaryDirectory() as t:
            white = os.path.join(t, "w.png"); drawn = os.path.join(t, "d.png")
            with open(white, "wb") as f: f.write(png([b"\x00" + b"\xff" * 60] * 20, 20))
            with open(drawn, "wb") as f: f.write(png([b"\x00" + b"\x00" * 60] * 20, 20))
            self.assertTrue(preview.png_is_blank(white)); self.assertFalse(preview.png_is_blank(drawn))

    def test_import_reports_duplicate_numbers_and_cell_ids(self):
        m = base_model()
        xml = dfd.to_drawio(m)
        xml = xml.replace("&lt;b&gt;3.0&lt;/b&gt;", "&lt;b&gt;2.0&lt;/b&gt;", 1)
        with tempfile.TemporaryDirectory() as t:
            p = os.path.join(t, "x.drawio")
            with open(p, "w", encoding="utf-8") as f: f.write(xml.replace("dfdId=3;", "").replace("dfdId=2;", ""))
            _, notes = dfd.import_drawio([p])
        self.assertTrue(any("two processes are numbered 2.0" in n for n in notes))

    def test_single_page_without_context_is_not_an_error(self):
        m = base_model(); m["diagrams"] = [m["diagrams"][1]]
        self.assertNotIn(("error", "S03"), codes(m))

    def test_grade_puts_meaning_before_numbering(self):
        iss = [{"code": "R12", "severity": "error"}, {"code": "N03", "severity": "warn"}, {"code": "R06", "severity": "error"}]
        self.assertEqual(sorted(iss, key=dfd.teach_weight)[0]["code"], "R06")

    def test_ids_written_as_displayed_are_accepted(self):
        raw = json.load(open(os.path.join(EX, "biblioteca.json"), encoding="utf-8"))
        txt = json.dumps(raw).replace('"expands": "2"', '"expands": "2.0"').replace('"2": "Emprestar livro"', '"2.0": "Emprestar livro"')
        with tempfile.TemporaryDirectory() as t:
            p = os.path.join(t, "m.json")
            with open(p, "w", encoding="utf-8") as f: f.write(txt)
            m = dfd.load(p)
        self.assertEqual([c for c in codes(m) if c[0] == "error"], [])

    def test_reports_in_portuguese_and_russian(self):
        import dfd_i18n
        for lang in ("pt", "ru"):
            missing = [c for c in TEACH_CODES if c not in dfd_i18n.HEAD[lang]]
            self.assertEqual(missing, [], lang)
        per, summ = dfd.grade([os.path.join(MUT, "05_black_hole.json")], lang="pt")
        self.assertIn("Resumo da turma", summ); self.assertIn("buraco negro", per["05_black_hole"])

    def test_new_naming_notes(self):
        m = base_model()
        m["entities"]["BDAT"] = "Base de dados da AT"; m["entities"]["LEI2"] = "Leitor"
        m["stores"]["D4"] = "Registar reservas"
        m["dictionary"]["Ciclo"] = "Parte + Ciclo"
        got = {c for _, c in codes(m)}
        for c in ("N12", "N13", "S08", "D04"): self.assertIn(c, got)

    def test_partial_split_is_an_error(self):
        m = base_model()
        d2 = m["diagrams"][2]
        names = [f["name"] for f in d2["flows"]]
        self.assertIn("Cota do livro", names); self.assertIn("Cartão de leitor", names)
        d2["flows"] = [f for f in d2["flows"] if f["name"] != "Cota do livro"]
        d2["flows"].append({"from": "LEI", "to": "2.2", "name": "Cartão de leitor"})
        self.assertIn("B06", {c for _, c in codes(m)})

    def test_g01_flags_phone_and_card_numbers_but_not_record_keys(self):
        m = base_model()
        m["dictionary"]["Comprovativo de empréstimo"] += " + Telefone da biblioteca + Número do cartão bancário"
        notes = " ".join(i["message"] for i in dfd.check(m) if i["code"] == "G01")
        self.assertIn("telefone da biblioteca", notes); self.assertIn("numero do cartao bancario", notes)
        m2 = dfd.load(os.path.join(EX, "webshop.json"))
        self.assertNotIn("G01", {i["code"] for i in dfd.check(m2)})     # Order number is a record key (@) / generated

    def test_grade_shows_naming_notes_and_survives_renamed_system(self):
        ref = os.path.join(EX, "biblioteca.json")
        m = dfd.load(ref)
        m["diagrams"][0]["processes"]["0"] = "Biblioteca"
        m["diagrams"][1]["processes"]["6"] = "Relatório mensal"          # noun name -> N01 note
        with tempfile.TemporaryDirectory() as t:
            p = os.path.join(t, "aluno.json")
            with open(p, "w", encoding="utf-8") as f: json.dump({k: v for k, v in m.items() if not k.startswith("_")}, f, ensure_ascii=False)
            per, summ = dfd.grade([p], reference=ref, lang="pt")
        self.assertIn("Nomes e detalhes", per["aluno"])
        self.assertIn("N01", per["aluno"])
        self.assertGreaterEqual(dfd.diff_models(dfd.load(ref), m)["flow_recall"], 0.9)

    def test_hand_drawn_gane_sarson_plain_boxes_are_processes(self):
        # processes drawn as plain boxes with the number on the first line (Gane-Sarson by hand)
        xml = ('<mxfile><diagram name="p"><mxGraphModel><root><mxCell id="0"/><mxCell id="1" parent="0"/>'
               '<mxCell id="a" value="Cliente" style="rounded=0;" vertex="1" parent="1"><mxGeometry x="0" y="0" width="100" height="50" as="geometry"/></mxCell>'
               '<mxCell id="b" value="0&lt;hr&gt;АИС" style="rounded=0;" vertex="1" parent="1"><mxGeometry x="200" y="0" width="100" height="80" as="geometry"/></mxCell>'
               '<mxCell id="c" value="1&lt;br&gt;Оформить" style="rounded=0;" vertex="1" parent="1"><mxGeometry x="400" y="0" width="100" height="80" as="geometry"/></mxCell>'
               '<mxCell id="d" value="D1 | Pedidos" style="rounded=0;" vertex="1" parent="1"><mxGeometry x="600" y="0" width="160" height="40" as="geometry"/></mxCell>'
               '<mxCell id="e1" value="Pedido" edge="1" parent="1" source="a" target="c"><mxGeometry relative="1" as="geometry"/></mxCell>'
               '<mxCell id="e2" value="Pedido" edge="1" parent="1" source="c" target="d"><mxGeometry relative="1" as="geometry"/></mxCell>'
               '</root></mxGraphModel></diagram></mxfile>')
        with tempfile.TemporaryDirectory() as t:
            p = os.path.join(t, "gs.drawio")
            with open(p, "w", encoding="utf-8") as f: f.write(xml)
            m, notes = dfd.import_drawio([p])
        self.assertEqual(m["notation"], "gane-sarson")
        self.assertEqual(list(m["entities"].values()), ["Cliente"])
        procs = [v for d_ in m["diagrams"] for v in d_["processes"].values()]
        self.assertTrue(any("Оформить" in v for v in procs), procs)
        self.assertEqual(m["stores"], {"D1": "Pedidos"})

    def test_unnumbered_swimlane_around_shapes_is_a_zone(self):
        xml = ('<mxfile><diagram name="p"><mxGraphModel><root><mxCell id="0"/><mxCell id="1" parent="0"/>'
               '<mxCell id="z" value="Loja" style="swimlane;" vertex="1" parent="1"><mxGeometry x="0" y="0" width="600" height="300" as="geometry"/></mxCell>'
               '<mxCell id="a" value="Cliente" style="rounded=0;" vertex="1" parent="1"><mxGeometry x="20" y="20" width="100" height="50" as="geometry"/></mxCell>'
               '<mxCell id="b" value="1 Registar" style="rounded=1;" vertex="1" parent="1"><mxGeometry x="200" y="100" width="100" height="80" as="geometry"/></mxCell>'
               '<mxCell id="e1" value="Pedido" edge="1" parent="1" source="a" target="b"><mxGeometry relative="1" as="geometry"/></mxCell>'
               '</root></mxGraphModel></diagram></mxfile>')
        with tempfile.TemporaryDirectory() as t:
            p = os.path.join(t, "sw.drawio")
            with open(p, "w", encoding="utf-8") as f: f.write(xml)
            m, notes = dfd.import_drawio([p])
        self.assertNotIn("Loja", [v for d_ in m["diagrams"] for v in d_["processes"].values()])
        self.assertTrue(any(v == "Cliente" for v in m["entities"].values()))

    def test_unnumbered_rounded_box_between_entities_is_a_process(self):
        xml = ('<mxfile><diagram name="p"><mxGraphModel><root><mxCell id="0"/><mxCell id="1" parent="0"/>'
               '<mxCell id="a" value="Cliente" style="rounded=0;" vertex="1" parent="1"><mxGeometry x="0" y="0" width="100" height="50" as="geometry"/></mxCell>'
               '<mxCell id="b" value="Registar pedido" style="rounded=1;" vertex="1" parent="1"><mxGeometry x="200" y="0" width="100" height="80" as="geometry"/></mxCell>'
               '<mxCell id="c" value="Loja" style="rounded=0;" vertex="1" parent="1"><mxGeometry x="400" y="0" width="100" height="50" as="geometry"/></mxCell>'
               '<mxCell id="e1" value="Pedido" edge="1" parent="1" source="a" target="b"><mxGeometry relative="1" as="geometry"/></mxCell>'
               '<mxCell id="e2" value="Confirmação" edge="1" parent="1" source="b" target="c"><mxGeometry relative="1" as="geometry"/></mxCell>'
               '</root></mxGraphModel></diagram></mxfile>')
        with tempfile.TemporaryDirectory() as t:
            p = os.path.join(t, "rr.drawio")
            with open(p, "w", encoding="utf-8") as f: f.write(xml)
            m, notes = dfd.import_drawio([p])
        self.assertIn("Registar pedido", [v for d_ in m["diagrams"] for v in d_["processes"].values()])
        self.assertTrue(any("sits between processes or entities" in n for n in notes))

    def test_hand_drawn_gane_sarson_store_box(self):
        xml = ('<mxfile><diagram name="p"><mxGraphModel><root><mxCell id="0"/><mxCell id="1" parent="0"/>'
               '<mxCell id="a" value="Cliente" style="rounded=0;" vertex="1" parent="1"><mxGeometry x="0" y="0" width="100" height="50" as="geometry"/></mxCell>'
               '<mxCell id="b" value="1.0 Registar pedido" style="rounded=1;" vertex="1" parent="1"><mxGeometry x="200" y="0" width="100" height="80" as="geometry"/></mxCell>'
               '<mxCell id="c" value="D1 | Pedidos" style="rounded=0;" vertex="1" parent="1"><mxGeometry x="400" y="0" width="160" height="40" as="geometry"/></mxCell>'
               '<mxCell id="e1" value="Pedido" edge="1" parent="1" source="a" target="b"><mxGeometry relative="1" as="geometry"/></mxCell>'
               '<mxCell id="e2" value="Pedido" edge="1" parent="1" source="b" target="c"><mxGeometry relative="1" as="geometry"/></mxCell>'
               '</root></mxGraphModel></diagram></mxfile>')
        with tempfile.TemporaryDirectory() as t:
            p = os.path.join(t, "gs.drawio")
            with open(p, "w", encoding="utf-8") as f: f.write(xml)
            m, notes = dfd.import_drawio([p])
        self.assertEqual(m["stores"], {"D1": "Pedidos"})
        self.assertTrue(any("labelled like a data store" in n for n in notes))

    def test_context_zone_and_ai_typos(self):
        m = base_model(); m["diagrams"][0]["processes"] = {"1": "Sistema"}
        for f in m["diagrams"][0]["flows"]:
            f["from"] = "1" if f["from"] == "0" else f["from"]; f["to"] = "1" if f["to"] == "0" else f["to"]
        self.assertIn("S10", {c for _, c in codes(m)})
        w = dfd.load(os.path.join(EX, "webshop.json"))
        w["boundaries"][0]["members"].append("CUSS"); w["boundaries"][1]["members"].append("CUS"); w["ai"] = {"bot": "agent"}
        got = [i["message"] for i in dfd.check(w) if i["code"] in ("S01", "S09")]
        self.assertTrue(any("CUSS" in g for g in got)); self.assertTrue(any("two trust zones" in g for g in got))
        self.assertTrue(any("'bot'" in g for g in got))

    def test_orient_needs_positions_and_does_not_write_by_default(self):
        with tempfile.TemporaryDirectory() as t:
            p = os.path.join(t, "m.json")
            src = open(os.path.join(EX, "webshop.json"), encoding="utf-8").read()
            with open(p, "w", encoding="utf-8") as f: f.write(src)
            r = subprocess.run([sys.executable, os.path.join(ROOT, "scripts", "dfd.py"), "orient", p, "--diagram", "1"], capture_output=True, text=True)
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertEqual(open(p, encoding="utf-8").read(), src)
            r = subprocess.run([sys.executable, os.path.join(ROOT, "scripts", "dfd.py"), "orient", p, "--diagram", "7"], capture_output=True, text=True)
            self.assertNotEqual(r.returncode, 0); self.assertNotIn("Traceback", r.stderr)

    def test_more_label_languages(self):
        m = base_model(); m["lang"] = "es"; m["levels"] = "neutral"
        m["diagrams"][1]["processes"]["1"] = "Registrar libro"
        self.assertEqual(dfd.diagram_title(m, m["diagrams"][1]), "Diagrama 0 – primera descomposición")
        self.assertTrue(dfd.looks_like_verb("Registrar libro", "es")); self.assertFalse(dfd.looks_like_verb("Gestión de libros", "es"))

    def test_grade_survives_unreadable_files(self):
        with tempfile.TemporaryDirectory() as t:
            bad = os.path.join(t, "bad.drawio")
            with open(bad, "w") as f: f.write("garbage")
            ok = os.path.join(t, "ok.drawio")
            with open(ok, "w", encoding="utf-8") as f: f.write(dfd.to_drawio(base_model()))
            per, summ = dfd.grade([bad, ok])
            self.assertIn("unreadable", summ)
            self.assertIn("ok", per)

class Outputs(unittest.TestCase):
    def test_cli_outputs(self):
        with tempfile.TemporaryDirectory() as t:
            for cmd, out in (("drawio", "x.drawio"), ("mermaid", "x.md"), ("tables", "t.md"), ("stride", "s.md")):
                r = subprocess.run([sys.executable, os.path.join(ROOT, "scripts", "dfd.py"), cmd,
                                    os.path.join(EX, "webshop.json"), "-o", os.path.join(t, out)], capture_output=True, text=True)
                self.assertEqual(r.returncode, 0, r.stderr)
                self.assertGreater(os.path.getsize(os.path.join(t, out)), 200)

class MediumNames(unittest.TestCase):
    def test_data_names_with_a_medium_word_are_not_flagged(self):
        import dfd as _d
        self.assertFalse(_d.is_medium("E-mail address"))
        self.assertFalse(_d.is_medium("API key rotation notice"))
        self.assertFalse(_d.is_medium("Адрес электронной почты"))
        self.assertTrue(_d.is_medium("Send e-mail"))
        self.assertTrue(_d.is_medium("Отправить по электронной почте"))

class NotationOverride(unittest.TestCase):
    def test_notation_flag_beats_detection(self):
        xml = ('<mxfile><diagram name="p"><mxGraphModel><root><mxCell id="0"/><mxCell id="1" parent="0"/>'
               '<mxCell id="a" value="Cliente" style="rounded=0;" vertex="1" parent="1"><mxGeometry x="0" y="0" width="100" height="50" as="geometry"/></mxCell>'
               '</root></mxGraphModel></diagram></mxfile>')
        with tempfile.TemporaryDirectory() as t:
            p = os.path.join(t, "n.drawio")
            with open(p, "w", encoding="utf-8") as f: f.write(xml)
            m, _ = dfd.import_drawio([p], "gane-sarson")
        self.assertEqual(m["notation"], "gane-sarson")

class CriticRound5(unittest.TestCase):
    def test_one_line_numbered_box_is_process_when_gane_sarson(self):
        xml = ('<mxfile><diagram name="p"><mxGraphModel><root><mxCell id="0"/><mxCell id="1" parent="0"/>'
               '<mxCell id="a" value="Cliente" style="rounded=0;" vertex="1" parent="1"><mxGeometry x="0" y="0" width="100" height="50" as="geometry"/></mxCell>'
               '<mxCell id="b" value="1 Receber pedido" style="rounded=0;" vertex="1" parent="1"><mxGeometry x="200" y="0" width="100" height="80" as="geometry"/></mxCell>'
               '</root></mxGraphModel></diagram></mxfile>')
        with tempfile.TemporaryDirectory() as t:
            p = os.path.join(t, "o.drawio")
            with open(p, "w", encoding="utf-8") as f: f.write(xml)
            m, _ = dfd.import_drawio([p], "gane-sarson")
        self.assertIn("Receber pedido", [v for d_ in m["diagrams"] for v in d_["processes"].values()])
        self.assertEqual(list(m["entities"].values()), ["Cliente"])

class StoryOrder(unittest.TestCase):
    def test_write_then_reply_is_not_a_break(self):
        m = {"lang": "en", "entities": {"C": "Customer"}, "stores": {"S": "Orders"}, "dictionary": {},
             "diagrams": [{"expands": None, "processes": {"1": "Register order"}, "flows": [
                 {"from": "C", "to": "1", "name": "Order"}, {"from": "1", "to": "S", "name": "Order"},
                 {"from": "1", "to": "C", "name": "Receipt"}]}]}
        problems, _, _ = dfd._replay(m, ["Order", "Receipt"], dfd.flatten(m))
        self.assertEqual(problems, [])

    def test_story_starting_at_a_process_output_is_a_problem(self):
        m = {"lang": "en", "entities": {"C": "Customer"}, "stores": {"S": "Orders"}, "dictionary": {},
             "diagrams": [{"expands": None, "processes": {"1": "Register order", "2": "Ship"}, "flows": [
                 {"from": "C", "to": "1", "name": "Order"}, {"from": "1", "to": "2", "name": "Packed"},
                 {"from": "2", "to": "C", "name": "Parcel"}]}]}
        problems, _, _ = dfd._replay(m, ["Parcel", "Order"], dfd.flatten(m))
        self.assertTrue(problems and "starts with a reply" in problems[0])
        m["stories"] = [{"name": "reply first", "flows": ["Parcel", "Order"]}]
        rep, _, _ = dfd.check_stories(m)
        self.assertTrue(rep[0][1])

class HandPositions(unittest.TestCase):
    def test_incomplete_positions_are_an_error(self):
        m = dfd.load(os.path.join(FIX, "eng_flat.json"))
        d = m["diagrams"][0]
        first = next(iter(d["processes"]))
        d["positions"] = {x: [0, 0] for x in d["processes"] if x != first}   # one process left without a place
        codes = {i["code"] for i in dfd.check(m) if i["severity"] == "error"}
        self.assertIn("S11", codes)

class Terminators(unittest.TestCase):
    def test_start_end_ellipse_is_a_note_not_a_process(self):
        xml = ('<mxfile><diagram name="p"><mxGraphModel><root><mxCell id="0"/><mxCell id="1" parent="0"/>'
               '<mxCell id="s" value="Início" style="ellipse;fillColor=#000000;" vertex="1" parent="1"><mxGeometry x="0" y="0" width="60" height="30" as="geometry"/></mxCell>'
               '<mxCell id="a" value="Cliente" style="rounded=0;" vertex="1" parent="1"><mxGeometry x="200" y="0" width="100" height="50" as="geometry"/></mxCell>'
               '</root></mxGraphModel></diagram></mxfile>')
        with tempfile.TemporaryDirectory() as t:
            p = os.path.join(t, "t.drawio")
            with open(p, "w", encoding="utf-8") as f: f.write(xml)
            m, notes = dfd.import_drawio([p])
        self.assertFalse([v for d_ in m["diagrams"] for v in d_["processes"].values()])
        self.assertTrue(any("start/end terminator" in n for n in notes))

class RussianCounts(unittest.TestCase):
    def test_plural_forms(self):
        from dfd_i18n import counts_text
        self.assertTrue(counts_text("ru", "total", 1, 2, 5).startswith("1 ошибка, 2 предупреждения, 5 заметок"))
        self.assertTrue(counts_text("ru", "total", 11, 0, 0).startswith("11 ошибок"))

class VagueNames(unittest.TestCase):
    def test_generic_process_names_are_flagged(self):
        m = dfd.load(os.path.join(FIX, "eng_flat.json"))
        m["diagrams"][0]["processes"]["9"] = "Handle data"
        m["diagrams"][0]["processes"]["8"] = "Process"
        hits = [i["message"] for i in dfd.check(m) if i["code"] == "N06"]
        self.assertTrue(any("'Handle data'" in h for h in hits), hits)
        self.assertTrue(any("'Process'" in h for h in hits), hits)

class PrivacyWorksheet(unittest.TestCase):
    def test_linddun_rows_have_candidates(self):
        m = dfd.load(os.path.join(FIX, "eng_flat.json"))
        sheet = dfd.to_stride(m, privacy=True)
        self.assertIn("U: does the person know", sheet)
        self.assertIn("Di/D:", sheet)
        self.assertNotIn("S: anyone can pretend", sheet)   # STRIDE text must not leak into LINDDUN

class InputChecks(unittest.TestCase):
    """Bad input is refused with a message, never silently read as something else."""
    def base(self, **extra):
        f = {"from": "1", "to": "D1", "name": "Pedido", "encrypted": None}
        f.update(extra)
        if f.get("encrypted") is None: f.pop("encrypted")
        return {"entities": {"C": "Cliente"}, "stores": {"D1": "Pedidos"}, "diagrams": [{"processes": {"1": "Registar"}, "flows": [f]}]}

    def test_encrypted_must_be_boolean(self):
        with self.assertRaises(SystemExit) as cm: dfd.validate(self.base(encrypted="no"), "m.json")
        self.assertIn("true or false", str(cm.exception))

    def test_numeric_ids_refused(self):
        m = self.base(); m["diagrams"][0]["flows"][0]["from"] = 1
        with self.assertRaises(SystemExit): dfd.validate(m, "m.json")

    def test_empty_name_refused(self):
        m = self.base(); m["entities"]["C"] = "  "
        with self.assertRaises(SystemExit): dfd.validate(m, "m.json")

    def test_latin1_file_gets_a_message_not_a_traceback(self):
        with tempfile.TemporaryDirectory() as t:
            p = os.path.join(t, "m.json")
            with open(p, "wb") as f: f.write('{"system": "caf\u00e9"}'.encode("latin-1"))
            with self.assertRaises(SystemExit) as cm: dfd.load(p)
            self.assertIn("save the file as UTF-8", str(cm.exception))

    def test_bom_is_accepted(self):
        with tempfile.TemporaryDirectory() as t:
            p = os.path.join(t, "m.json")
            with open(p, "wb") as f: f.write(b"\xef\xbb\xbf" + json.dumps(self.base()).encode("utf-8"))
            self.assertIn("entities", dfd.load(p))

    def test_valid_model_passes(self):
        dfd.validate(self.base(encrypted=True), "m.json")

class LanguageGuess(unittest.TestCase):
    def import_labels(self, labels):
        cells = "".join(f'<mxCell id="c{i}" value="{v}" style="rounded={1 if v[:1].isdigit() else 0};" vertex="1" parent="1"><mxGeometry x="{i * 150}" y="0" width="120" height="50" as="geometry"/></mxCell>'
                        for i, v in enumerate(labels))
        xml = ('<mxfile><diagram name="p"><mxGraphModel><root><mxCell id="0"/><mxCell id="1" parent="0"/>'
               + cells + '</root></mxGraphModel></diagram></mxfile>')
        with tempfile.TemporaryDirectory() as t:
            p = os.path.join(t, "o.drawio")
            with open(p, "w", encoding="utf-8") as f: f.write(xml)
            return dfd.import_drawio([p])

    def test_small_unaccented_portuguese_page_is_portuguese_and_says_so(self):
        m, notes = self.import_labels(["Cliente", "1 Registar encomenda", "Encomenda", "Recibo"])
        self.assertEqual(m["lang"], "pt")
        self.assertTrue(any("language guessed: pt" in n for n in notes))

    def test_small_english_page_stays_english(self):
        m, _ = self.import_labels(["Customer", "1 Register order", "Order", "Receipt"])
        self.assertEqual(m["lang"], "en")

    def test_guess_is_a_vote_over_labels(self):
        self.assertEqual(dfd.guess_label_lang(["Cliente", "Registar encomenda", "Fornecedor"]), ("pt", 1))
        self.assertEqual(dfd.guess_label_lang([]), ("en", 0))

class ProcessZero(unittest.TestCase):
    def test_process_zero_on_a_threat_model_page_is_not_its_own_parent(self):
        m = dfd.load(os.path.join(FIX, "eng_flat.json"))
        ext = next(iter(m["entities"]))
        m["diagrams"][0]["processes"]["0"] = "System"
        m["diagrams"][0]["flows"].append({"from": ext, "to": "worker", "name": "Pay"})
        self.assertNotIn("B02", [c for _, c in codes(m)])

class LabelDistance(unittest.TestCase):
    def test_context_labels_touch_their_own_arrow_and_no_other_arrow_is_as_close(self):
        # the gap is measured from the label box (not its centre): a wide label beside a vertical arrow touches it
        m = dfd.load(os.path.join(EX, "webshop.json"))
        dfd.to_drawio(m)
        ctx = m["diagrams"][0]["_metrics"]
        self.assertIn("label_gap_max", ctx)
        self.assertLessEqual(ctx["label_gap_max"], dfd.ATTACH_GAP)
        self.assertEqual(ctx["labels_detached"], 0)
        self.assertEqual(ctx["label_overlaps"], 0)

class OffPageReference(unittest.TestCase):
    """A decomposition page may refer to a process drawn on another page (an off-page box). That reference is not one
    of the page's own processes: it used to make a page under process 3 look like a child of 0 (false errors R12, R06,
    S06, B01 when an assistant drew the Padaria model)."""
    def test_page_parent_ignores_undotted_references(self):
        self.assertEqual(dfd.page_parent(["3.1", "3.2", "4"]), "3")
        self.assertEqual(dfd.page_parent(["1", "2", "3"]), "0")
        self.assertEqual(dfd.page_parent(["2.1", "3.1"]), "0")

    def test_off_page_reference_keeps_the_parent_through_a_round_trip(self):
        F = lambda a, b, n: {"from": a, "to": b, "name": n}     # dict flows, as dfd.load produces them
        m = {"system": "Shop", "lang": "en", "levels": "neutral", "notation": "yourdon",
             "entities": {"CLI": "Customer"}, "stores": {"D1": "Orders"},
             "dictionary": {"Order": "Id + Items", "Receipt": "Id + Total", "Items": "Item + Quantity"},
             "diagrams": [
                 {"expands": None, "processes": {"0": "Shop"},
                  "flows": [F("CLI", "0", "Order"), F("0", "CLI", "Receipt")]},
                 {"expands": "0", "processes": {"1": "Take order", "2": "Pack", "3": "Ship", "4": "Invoice"},
                  "flows": [F("CLI", "1", "Order"), F("1", "D1", "Order"), F("2", "3", "Items"),
                            F("3", "4", "Items"), F("4", "CLI", "Receipt")]},
                 {"expands": "3", "processes": {"3.1": "Label", "3.2": "Hand over"},
                  "flows": [F("CLI", "3.1", "Order"), F("3.1", "3.2", "Items"), F("3.2", "4", "Items")]}]}
        xml = dfd.to_drawio(m)
        with tempfile.NamedTemporaryFile("w", suffix=".drawio", delete=False, encoding="utf-8") as f:
            f.write(xml); path = f.name
        try:
            back, _ = dfd.import_drawio([path])
        finally:
            os.unlink(path)
        page = back["diagrams"][2]
        self.assertEqual(page["expands"], "3")
        self.assertEqual(sorted(page["processes"]), ["3.1", "3.2"])
        ends = {(f[0], f[1]) if isinstance(f, list) else (f["from"], f["to"]) for f in page["flows"]}
        self.assertIn(("3.2", "4"), ends)                  # the reference itself survives the round trip

class FuzzRegressions(unittest.TestCase):
    """Found by the robustness run (2026-12-10). Two fixtures from that run reproduce the old bugs on the committed code:
    the drawing of a model with trust zones depended on the hash seed, and an automatic layout put a process over an
    entity. A self-loop crashed the drawing; the refinement's judge drew a different page than the one drawn."""
    FIXTURES = [os.path.join(FIX, "fuzz_zones_overlap.json"), os.path.join(FIX, "fuzz_zones_seed.json")]

    def test_self_loop_is_not_drawn_and_does_not_crash(self):
        m = {"entities": {"E": "Customer"}, "stores": {}, "diagrams": [
            {"expands": None, "processes": {"0": "System"}, "flows": [{"from": "E", "to": "E", "name": "loop"}]}]}
        self.assertIn("<mxfile", dfd.to_drawio(m))

    def test_auto_layout_with_zones_is_the_same_under_any_hash_seed(self):
        for path in self.FIXTURES:
            src = dfd.load(path)
            for d in src["diagrams"]: d.pop("positions", None)
            with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False, encoding="utf-8") as f:
                json.dump(src, f, ensure_ascii=False); tmp = f.name
            code = ("import sys, hashlib; sys.path.insert(0, %r); import dfd; m = dfd.load(%r); "
                    "print(hashlib.md5(dfd.to_drawio(m).encode()).hexdigest())") % (os.path.join(ROOT, "scripts"), tmp)
            try:
                hashes = set()
                for seed in ("0", "1", "2"):
                    env = dict(os.environ, PYTHONHASHSEED=seed)
                    r = subprocess.run([sys.executable, "-B", "-c", code], env=env, capture_output=True, text=True, timeout=300)
                    self.assertEqual(r.returncode, 0, r.stderr)
                    hashes.add(r.stdout.strip())
            finally:
                os.unlink(tmp)
            self.assertEqual(len(hashes), 1, f"{os.path.basename(path)}: the drawing depends on the hash seed")

    def test_automatic_layout_with_zones_has_no_overlapping_elements(self):
        # run under fixed hash seeds: the old overlap depended on the seed (0 and 2 overlapped, 1 did not)
        code = ("import sys; sys.path.insert(0, %r); import dfd; m = dfd.load(%r); n = 0\n"
                "for d in m['diagrams']:\n"
                "    d.pop('positions', None)\n"
                "    pos = dfd.layout(m, d, dfd.split_heavy(m, d))\n"
                "    bx = {x: (p[0], p[1], p[0] + dfd.size(m, d, x)[0], p[1] + dfd.size(m, d, x)[1]) for x, p in pos.items()}\n"
                "    ks = list(bx)\n"
                "    for i, a in enumerate(ks):\n"
                "        for b in ks[i + 1:]:\n"
                "            A, B = bx[a], bx[b]\n"
                "            if min(A[2], B[2]) - max(A[0], B[0]) > 0 and min(A[3], B[3]) - max(A[1], B[1]) > 0: n += 1\n"
                "print(n)") % (os.path.join(ROOT, "scripts"), self.FIXTURES[0])
        for seed in ("0", "1", "2"):
            env = dict(os.environ, PYTHONHASHSEED=seed)
            r = subprocess.run([sys.executable, "-B", "-c", code], env=env, capture_output=True, text=True, timeout=300)
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertEqual(r.stdout.strip(), "0", f"seed {seed}: overlapping elements in the automatic layout")

    def test_refinement_judges_the_page_that_is_drawn(self):
        m = {"system": "Shop", "lang": "en", "levels": "neutral", "notation": "yourdon",
             "entities": {"CLI": "Customer"}, "stores": {"D1": "Orders"},
             "dictionary": {"Order": "Id + Items", "Receipt": "Id + Total", "Items": "Item + Quantity"},
             "diagrams": [
                 {"expands": None, "processes": {"0": "Shop"},
                  "flows": [{"from": "CLI", "to": "0", "name": "Order"}, {"from": "0", "to": "CLI", "name": "Receipt"}]},
                 {"expands": "0", "processes": {"1": "Take order", "2": "Pack", "3": "Ship", "4": "Invoice"},
                  "flows": [{"from": "CLI", "to": "1", "name": "Order"}, {"from": "1", "to": "D1", "name": "Order"},
                            {"from": "2", "to": "3", "name": "Items"}, {"from": "3", "to": "4", "name": "Items"},
                            {"from": "4", "to": "CLI", "name": "Receipt"}]},
                 {"expands": "3", "processes": {"3.1": "Label", "3.2": "Hand over"},
                  "flows": [{"from": "CLI", "to": "3.1", "name": "Order"}, {"from": "3.1", "to": "3.2", "name": "Items"},
                            {"from": "3.2", "to": "4", "name": "Items"}]}]}
        dfd.to_drawio(m)
        drawn = dict(m["diagrams"][2]["_metrics"])
        judged = dfd._metrics_for(m, 2, None)
        self.assertEqual(judged, drawn)          # every metric, including the flow count (a reference to 4 was dropped)

class ReviewFixes(unittest.TestCase):
    """Fixes from the code and doc review of 2026-12-10."""
    def test_technology_names_are_physical_names(self):
        for name in ("Token JWT", "PostgreSQL de encomendas", "Cache Redis", "Tópico Kafka"):
            self.assertTrue(dfd.PHYSICAL.search(" " + dfd.norm(name) + " "), name)
        self.assertFalse(dfd.PHYSICAL.search(" " + dfd.norm("Encomendas do dia") + " "))
    def test_sync_never_saves_positions_on_the_context_page(self):
        m = dfd.load(os.path.join(EX, "webshop.json"))
        d = m["diagrams"][0]
        d.pop("positions", None)
        with tempfile.TemporaryDirectory() as td:
            model_path = os.path.join(td, "m.json"); drawio_path = os.path.join(td, "m.drawio")
            with open(model_path, "w", encoding="utf-8") as f: json.dump(m, f, ensure_ascii=False)
            with open(drawio_path, "w", encoding="utf-8") as f: f.write(dfd.to_drawio(m))
            r = subprocess.run([sys.executable, "-B", os.path.join(ROOT, "scripts", "dfd.py"), "sync", model_path, drawio_path, "--write"],
                               capture_output=True, text=True, timeout=300)
            self.assertEqual(r.returncode, 0, r.stderr)
            back = json.load(open(model_path, encoding="utf-8"))
        self.assertNotIn("positions", back["diagrams"][0])          # the context page stays automatic
    def test_refinement_keeps_the_size_of_an_element_saved_with_four_numbers(self):
        m = dfd.load(os.path.join(EX, "biblioteca.json"))
        di = 2
        pos = {k: list(v) for k, v in m["diagrams"][di]["positions"].items()}
        x = next(iter(pos))
        pos[x] = pos[x][:2] + [200, 60]
        cur, _, _ = dfd.refine_positions(m, di, pos, budget=1, workers=1, log=lambda *_: None)
        self.assertEqual(cur[x][2:], [200, 60])
    def test_baseline_is_measured_on_the_automatic_layout(self):
        m = dfd.load(os.path.join(EX, "webshop.json"))              # page 1 keeps its saved positions
        auto = dfd._baseline_metrics(m, 1)["entities_inside"]
        d = m["diagrams"][1]
        d["positions"]["CUS"] = list(d["positions"]["1"][:2])       # the customer saved on top of process 1
        self.assertEqual(len(dfd.entities_inside(m, 1, dfd.layout(m, d, dfd.pin_copies(m, d)))), 1)   # inside, as saved
        self.assertEqual(dfd._baseline_metrics(m, 1)["entities_inside"], auto)

    def test_spanish_si_marks_a_condition_inside_a_name(self):
        self.assertTrue(dfd.CONTROL.search(" " + dfd.norm("Pedido si hay stock") + " "))
        self.assertFalse(dfd.CONTROL.search(" " + dfd.norm("Gestión de sistemas") + " "))   # a word that starts with "si" is not "si"

    def test_technology_names_are_noted_in_every_profile(self):
        m = dfd.load(os.path.join(FIX, "eng_flat.json"))            # threat-model profile: no levels
        m["diagrams"][0]["flows"][0]["name"] = "Token JWT"
        sid = next(iter(m["stores"]))
        m["stores"][sid] = "Base de dados PostgreSQL"
        messages = [i["message"] for i in dfd.check(m) if i["code"] == "N09"]
        self.assertTrue(any("Token JWT" in s for s in messages), messages)          # the flow
        self.assertTrue(any("PostgreSQL" in s for s in messages), messages)         # the store

    def test_unknown_crud_letter_is_an_error_and_tables_still_run(self):
        m = dfd.load(os.path.join(EX, "biblioteca.json"))
        f = next(f for f in m["diagrams"][1]["flows"] if f["from"] in m["stores"] or f["to"] in m["stores"])
        f["op"] = "Z"
        self.assertIn(("error", "S12"), [(i["severity"], i["code"]) for i in dfd.check(m)])
        self.assertIn("CRUD", dfd.to_tables(m))             # the matrix still renders; the bad letter is left out

    def test_english_name_that_starts_with_a_verb_is_a_verb_phrase(self):
        for name in ("Approve loan application", "Update customer database", "Check application", "Validate payment system", "Submit tax application"):
            self.assertTrue(dfd.looks_like_verb(name, "en"), name)
        for name in ("Order management", "Route planner", "Fee calculation"):
            self.assertFalse(dfd.looks_like_verb(name, "en"), name)
    def test_page_with_only_text_is_skipped_not_read_as_a_decomposition_of_0(self):
        src = dfd.load(os.path.join(EX, "biblioteca.json"))
        notas = ('<diagram id="notas" name="Notas"><mxGraphModel><root><mxCell id="0"/><mxCell id="1" parent="0"/>'
                 '<mxCell id="t" value="Notas: rever os prazos" style="text;html=1;" vertex="1" parent="1">'
                 '<mxGeometry x="40" y="40" width="200" height="30" as="geometry"/></mxCell></root></mxGraphModel></diagram>')
        def read(xml):
            with tempfile.NamedTemporaryFile("w", suffix=".drawio", delete=False, encoding="utf-8") as f:
                f.write(xml); path = f.name
            try:
                return dfd.import_drawio([path])
            finally:
                os.unlink(path)
        drawn = dfd.to_drawio(src)
        base, _ = read(drawn)
        back, notes = read(drawn.replace("<diagram ", notas + "<diagram ", 1))     # the text page comes first
        self.assertEqual([{k: v for k, v in d.items() if k != "page"} for d in back["diagrams"]],
                         [{k: v for k, v in d.items() if k != "page"} for d in base["diagrams"]])
        self.assertTrue(any("Notas" in n for n in notes), notes)
        self.assertFalse([i for i in dfd.check(back) if i["code"] == "S06"])
    def test_numbered_hexagon_is_a_process_and_its_note_never_says_remove(self):
        xml = """<mxfile><diagram name="Page-1"><mxGraphModel><root><mxCell id="0"/><mxCell id="1" parent="0"/>
<mxCell id="c" value="Customer" style="rounded=0;" vertex="1" parent="1"><mxGeometry x="0" y="100" width="120" height="60" as="geometry"/></mxCell>
<mxCell id="p1" value="1.0 Receive order" style="ellipse;" vertex="1" parent="1"><mxGeometry x="200" y="100" width="120" height="120" as="geometry"/></mxCell>
<mxCell id="p4" value="4.0 Confirm delivery" style="shape=hexagon;perimeter=hexagonPerimeter2;" vertex="1" parent="1"><mxGeometry x="500" y="100" width="120" height="80" as="geometry"/></mxCell>
<mxCell id="d" value="Approved?" style="rhombus;" vertex="1" parent="1"><mxGeometry x="500" y="300" width="120" height="80" as="geometry"/></mxCell>
<mxCell id="e1" style="endArrow=block;" edge="1" parent="1" source="c" target="p1"><mxGeometry relative="1" as="geometry"/></mxCell>
<mxCell id="e2" value="Order" style="endArrow=block;" edge="1" parent="1" source="p1" target="p4"><mxGeometry relative="1" as="geometry"/></mxCell>
</root></mxGraphModel></diagram></mxfile>"""
        with tempfile.NamedTemporaryFile("w", suffix=".drawio", delete=False, encoding="utf-8") as f:
            f.write(xml); path = f.name
        try:
            m, notes = dfd.import_drawio([path])
        finally:
            os.unlink(path)
        d = m["diagrams"][0]
        self.assertEqual(sorted(d["processes"]), ["1", "4"])                 # the hexagon is process 4; the diamond is no process
        self.assertEqual(d["processes"]["4"], "Confirm delivery")
        self.assertIn(("1", "4", "Order"), {(f["from"], f["to"], f["name"]) for f in d["flows"]})
        joined = " ".join(notes)
        self.assertIn("circle or a rounded box", joined)
        self.assertNotIn("remove", joined)                                    # the notes advise a shape change, never deleting a process

    def test_process_limit_message_states_the_working_range(self):
        for lang in ("en", "pt", "ru"):
            text = dfd_i18n.msg("R11.over", lang, n=10)
            self.assertIn("3–9", text, lang)
            self.assertNotIn("7±2", text, lang)

    def test_drawio_and_mermaid_warn_about_check_errors(self):
        bad = os.path.join(HERE, "fixtures", "mutations", "05_black_hole.json")     # one error (R06)
        good = os.path.join(EX, "biblioteca.json")
        def run(cmd, model, *flags):
            with tempfile.TemporaryDirectory() as t:
                return subprocess.run([sys.executable, "-B", os.path.join(ROOT, "scripts", "dfd.py"), cmd, model, "-o", os.path.join(t, "out"), *flags],
                                      capture_output=True, text=True, timeout=300)
        for cmd in ("drawio", "mermaid"):
            r = run(cmd, bad)
            self.assertEqual(r.returncode, 0, r.stderr)                              # the output is still written
            self.assertIn("model has 1 check errors: run check", r.stderr)
            self.assertEqual(run(cmd, bad, "--strict").returncode, 1)
            r = run(cmd, good)
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertNotIn("check errors", r.stderr)

    def test_metrics_names_the_flow_that_crosses_a_shape(self):
        path = os.path.join(EX, "webshop.json")
        with open(path, encoding="utf-8") as fh: raw = json.load(fh)
        page = raw["diagrams"][1]; pos = page["positions"]
        def length(f): return abs(pos[f["from"]][0] - pos[f["to"]][0]) + abs(pos[f["from"]][1] - pos[f["to"]][1])
        f = max(page["flows"], key=length)                                  # the longest drawn flow
        mid = [(pos[f["from"]][0] + pos[f["to"]][0]) // 2, (pos[f["from"]][1] + pos[f["to"]][1]) // 2]
        blocker = next(x for x in pos if x not in (f["from"], f["to"]))
        pos[blocker] = [mid[0] - 100, mid[1] - 100, 200, 200]               # a shape now sits on the middle of that line
        with tempfile.TemporaryDirectory() as t:
            model = os.path.join(t, "m.json")
            with open(model, "w", encoding="utf-8") as fh: json.dump(raw, fh, ensure_ascii=False)
            r = subprocess.run([sys.executable, "-B", os.path.join(ROOT, "scripts", "dfd.py"), "metrics", model],
                               capture_output=True, text=True, timeout=300)
        self.assertEqual(r.returncode, 0, r.stderr)
        dfd.apply_rules(dfd.load(path))                                     # the numbering the command uses (1 -> 1.0)
        want = f"'{f['name']}' {dfd.disp_pid(f['from'])} -> {dfd.disp_pid(f['to'])}"
        self.assertIn("lines through shapes: " + want, r.stdout)
        self.assertIn('"lines_through_shapes": ', r.stdout)                 # the JSON line is still printed

    def test_check_strict_fails_on_warnings_too(self):
        fix = os.path.join(HERE, "fixtures", "mutations")
        def exit_code(name, *flags):
            r = subprocess.run([sys.executable, "-B", os.path.join(ROOT, "scripts", "dfd.py"), "check", os.path.join(fix, name), *flags],
                               capture_output=True, text=True, timeout=300)
            return r.returncode
        self.assertEqual(exit_code("05_black_hole.json"), 1)                       # an error
        self.assertEqual(exit_code("05_black_hole.json", "--strict"), 1)
        self.assertEqual(exit_code("28_unused_entity.json"), 0)                    # a warning alone: default exit stays 0
        self.assertEqual(exit_code("28_unused_entity.json", "--strict"), 1)
        self.assertEqual(exit_code("11_process_noun_inventory.json", "--strict"), 0)   # notes never fail

    def test_strict_help_says_which_findings_fail(self):
        env = dict(os.environ, COLUMNS="400")                               # argparse wraps help text at the terminal width
        def help_of(cmd):
            r = subprocess.run([sys.executable, "-B", os.path.join(ROOT, "scripts", "dfd.py"), cmd, "-h"],
                               capture_output=True, text=True, env=env, timeout=300)
            return r.stdout
        self.assertIn("exit 1 on errors and warnings", help_of("check"))
        for cmd in ("drawio", "mermaid"):
            self.assertIn("warnings never fail this", help_of(cmd))
    def test_swimlane_read_as_a_trust_boundary_gets_a_drawing_note(self):
        xml = """<mxfile><diagram name="Page-1"><mxGraphModel><root><mxCell id="0"/><mxCell id="1" parent="0"/>
<mxCell id="c" value="Customer" style="rounded=0;" vertex="1" parent="1"><mxGeometry x="0" y="100" width="120" height="60" as="geometry"/></mxCell>
<mxCell id="z" value="Backend" style="swimlane;" vertex="1" parent="1"><mxGeometry x="200" y="40" width="300" height="240" as="geometry"/></mxCell>
<mxCell id="p2" value="2.1 Validate order" style="ellipse;" vertex="1" parent="z"><mxGeometry x="60" y="60" width="120" height="120" as="geometry"/></mxCell>
<mxCell id="p3" value="2.2 Receive order" style="ellipse;" vertex="1" parent="1"><mxGeometry x="0" y="240" width="120" height="60" as="geometry"/></mxCell>
<mxCell id="e1" style="endArrow=block;" edge="1" parent="1" source="c" target="p2"><mxGeometry relative="1" as="geometry"/></mxCell>
</root></mxGraphModel></diagram></mxfile>"""
        with tempfile.NamedTemporaryFile("w", suffix=".drawio", delete=False, encoding="utf-8") as f:
            f.write(xml); path = f.name
        try:
            m, notes = dfd.import_drawio([path])
        finally:
            os.unlink(path)
        self.assertEqual(m["boundaries"], [{"name": "Backend", "members": ["2.1"]}])      # still read as a zone, as before
        self.assertTrue(any("Backend" in n and "remove it if it only groups" in n for n in notes), notes)

    def test_drawio_not_saved_as_utf8_is_told_to_be_saved_as_utf8(self):
        src = dfd.load(os.path.join(EX, "biblioteca.json"))
        cases = {"latin1": dfd.to_drawio(src).encode("latin-1"),           # Portuguese accents, saved as Latin-1
                 "declared": b'<?xml version="1.0" encoding="ISO-8859-1"?>\n<mxfile><diagram name="x"></mxfile>',
                 "broken": b"<mxfile><diagram name='x'><mxGraphModel>"}   # valid UTF-8, only truncated: no encoding advice
        for name, raw in cases.items():
            with self.subTest(name), tempfile.TemporaryDirectory() as td:
                p = os.path.join(td, "x.drawio")
                with open(p, "wb") as f: f.write(raw)
                with self.assertRaises(SystemExit) as cm:
                    dfd.import_drawio([p])
                self.assertEqual("save the file as UTF-8" in str(cm.exception), name != "broken", str(cm.exception))

    def test_layout_write_keeps_the_previous_model_as_bak(self):
        # layout --write over saved positions: the old file is kept as <model>.bak in the same folder, and the run says so
        with open(os.path.join(EX, "biblioteca.json"), "rb") as f: old = f.read()
        with tempfile.TemporaryDirectory() as td:
            model_path = os.path.join(td, "model.json")
            with open(model_path, "wb") as f: f.write(old)
            r = subprocess.run([sys.executable, "-B", os.path.join(ROOT, "scripts", "dfd.py"), "layout", model_path,
                                "--diagram", "2", "--budget", "20", "--write"], capture_output=True, text=True, timeout=600)
            self.assertEqual(r.returncode, 0, r.stderr)
            with open(model_path + ".bak", "rb") as f: self.assertEqual(f.read(), old)
            self.assertIn("model.json.bak", r.stdout)

    def test_layout_names_each_missed_target_with_its_number(self):
        # a kept layout that misses a target gets one warning line for its page: every miss by name, with the number
        m = dfd.load(os.path.join(EX, "biblioteca.json"))
        lines = []
        miss = dfd.report_misses(m, m["diagrams"][0], {"crossings": 0, "labels_on_shapes": 2, "labels_detached": 15}, log=lines.append)
        self.assertEqual(miss, [("labels_on_shapes", 2), ("labels_detached", 15)])
        self.assertEqual(len(lines), 1)
        self.assertIn("labels_on_shapes 2", lines[0]); self.assertIn("labels_detached 15", lines[0])
        self.assertNotIn("crossings", lines[0])
        self.assertEqual(dfd.report_misses(m, m["diagrams"][0], {"crossings": 0, "labels_on_shapes": 0}, log=lines.append), [])
        self.assertEqual(len(lines), 1)                       # a page that hits every target says nothing

    def test_sync_write_keeps_the_previous_model_as_bak(self):
        # sync --write over saved positions keeps the old file as <model>.bak, as layout --write does
        m = dfd.load(os.path.join(EX, "webshop.json"))        # page 1 has saved positions
        with open(os.path.join(EX, "webshop.json"), "rb") as f: old = f.read()
        with tempfile.TemporaryDirectory() as td:
            model_path = os.path.join(td, "model.json"); drawio_path = os.path.join(td, "model.drawio")
            with open(model_path, "wb") as f: f.write(old)
            with open(drawio_path, "w", encoding="utf-8") as f: f.write(dfd.to_drawio(m))
            r = subprocess.run([sys.executable, "-B", os.path.join(ROOT, "scripts", "dfd.py"), "sync", model_path, drawio_path, "--write"],
                               capture_output=True, text=True, timeout=300)
            self.assertEqual(r.returncode, 0, r.stderr)
            with open(model_path + ".bak", "rb") as f: self.assertEqual(f.read(), old)
            self.assertIn("model.json.bak", r.stdout)

    def test_a_label_stack_gets_a_wider_grid(self):
        # item D: six two-line labels between two processes stack in the gap between them, so the grid gets wider and
        # taller; one flow between two processes keeps the default grid
        def page(n):
            flows = [{"from": "1", "to": "2", "name": f"Dados {k}", "protocol": "HTTPS", "auth": "token de sessão"} for k in range(n)]
            return {"lang": "en", "notation": "gane-sarson", "entities": {}, "stores": {},
                    "diagrams": [{"expands": "0", "processes": {"1": "Check order", "2": "Ship order"}, "flows": flows}]}
        six, one = page(6), page(1)
        gx, gy = dfd.label_grid(six, six["diagrams"][0])
        self.assertGreater(gx, dfd.ARRANGE_GRID[0])
        self.assertGreaterEqual(gy, 300)                 # six stacked labels of 42 px, plus the two 100 px shapes
        self.assertEqual(dfd.label_grid(one, one["diagrams"][0]), dfd.ARRANGE_GRID)

    def test_the_same_search_keeps_the_same_layout(self):
        # auto_layout ranks its results in job order and stops on a job count, so two runs of one search agree
        m = {"lang": "en", "notation": "gane-sarson", "entities": {}, "stores": {},
             "diagrams": [{"expands": "0", "processes": {"1": "Check order", "2": "Ship order"},
                           "flows": [{"from": "1", "to": "2", "name": f"Dados {k}", "protocol": "HTTPS", "auth": "token de sessão"}
                                     for k in range(6)]}]}
        first = dfd.auto_layout(m, 0, tries=2, iters=3000, log=lambda *_: None, budget=600)
        second = dfd.auto_layout(m, 0, tries=2, iters=3000, log=lambda *_: None, budget=600)
        self.assertEqual(first[0], second[0])                       # the same positions
        self.assertEqual(first[1], second[1])                       # and the same metrics

    def test_context_flow_plaintext_pii_across_a_boundary_is_an_error(self):
        m = dfd.load(os.path.join(FIX, "inherit_child.json"))       # decomposed, so flatten() drops this context flow
        found = [(i["severity"], i["diagram"], i["code"]) for i in dfd.check(m)]
        self.assertIn(("error", dfd.diagram_title(m, m["diagrams"][0]), "E02"), found)

    def test_accepted_risk_on_a_context_flow_prints_a_note_naming_the_owner(self):
        m = dfd.load(os.path.join(FIX, "inherit_child.json"))
        receipt = next(f for f in m["diagrams"][0]["flows"] if f["name"] == "Receipt")
        receipt["accepted_risk"] = "receipt has no card data; owner: shop owner, review 2027-06"
        notes = [i for i in dfd.check(m) if i["code"] == "E02" and i["diagram"] == dfd.diagram_title(m, m["diagrams"][0])
                 and "'Receipt'" in i["message"]]
        self.assertEqual([i["severity"] for i in notes], ["info"])
        self.assertIn("owner: shop owner, review 2027-06", notes[0]["message"])

    def test_child_flow_inherits_protocol_auth_encryption_and_class(self):
        m = dfd.load(os.path.join(FIX, "inherit_child.json"))       # the child 'Order' sets none of its annotations
        child = next(f for f in dfd.flatten(m) if f["name"] == "Order" and f["to"] == "1")
        self.assertEqual((child["protocol"], child["encrypted"], child["data"]), ("HTTP", False, "PII"))
        self.assertNotIn("E03", [i["code"] for i in dfd.check(m)])     # no 'not classified' any more

    def test_a_child_flow_keeps_the_value_it_sets(self):
        m = dfd.load(os.path.join(FIX, "inherit_child.json"))
        m["diagrams"][1]["flows"][0]["protocol"] = "HTTPS"          # its own protocol wins; the rest is inherited
        child = next(f for f in dfd.flatten(m) if f["name"] == "Order" and f["to"] == "1")
        self.assertEqual((child["protocol"], child["encrypted"], child["data"]), ("HTTPS", False, "PII"))

    def test_an_inherited_plaintext_flow_is_tagged_in_the_stride_worksheet(self):
        txt = dfd.to_stride(dfd.load(os.path.join(FIX, "inherit_child.json")))
        self.assertIn("Order [PII · HTTP · plaintext]", txt)

    def test_a_child_flow_without_a_class_is_told_what_to_do(self):
        m = dfd.load(os.path.join(FIX, "inherit_child.json"))
        m["diagrams"][0]["flows"].append({"from": "CLI", "to": "0", "name": "Order"})   # a second 'Order': the child cannot tell which it refines
        msgs = [i["message"] for i in dfd.check(m) if i["code"] == "E03"]
        self.assertTrue(any("add \"data\" to this flow" in s for s in msgs), msgs)
        self.assertFalse(any("not classified at all" in s for s in msgs), msgs)

    def test_a_renamed_child_flow_is_one_b03_with_the_rename_hint(self):
        m = dfd.load(os.path.join(FIX, "inherit_child.json"))
        m["diagrams"][1]["flows"][0]["name"] = "Purchase"           # the child's 'Order' renamed: one error, not 'missing' plus 'name differs'
        bal = [(i["code"], i["message"]) for i in dfd.check(m) if i["code"] in ("B01", "B03")]
        self.assertEqual([c for c, _ in bal], ["B03"], bal)
        self.assertIn("'Order'", bal[0][1]); self.assertIn("rename", bal[0][1])

    def test_a_child_flow_with_no_name_does_not_stop_the_check(self):
        m = dfd.load(os.path.join(FIX, "inherit_child.json"))
        m["diagrams"][1]["flows"][3]["name"] = None                  # the child's 'Receipt' to the customer, unnamed
        self.assertIn("B01", [i["code"] for i in dfd.check(m)])     # a missing parent flow is still reported

    def test_ambiguous_parent_flows_are_not_guessed(self):
        m = dfd.load(os.path.join(FIX, "inherit_child.json"))
        m["diagrams"][0]["flows"].append({"from": "CLI", "to": "0", "name": "Purchase", "protocol": "HTTPS", "auth": "session"})
        m["diagrams"][1]["flows"].append({"from": "CLI", "to": "1", "name": "Request"})   # matches neither parent flow by name
        req = next(f for f in dfd.flatten(m) if f["name"] == "Request")
        self.assertNotIn("data", req); self.assertNotIn("protocol", req)

    def test_child_flow_does_not_repeat_the_e02_its_parent_reports(self):
        m = dfd.load(os.path.join(FIX, "inherit_child.json"))       # the child 'Order' only inherits the context flow's plaintext PII
        e02 = [(i["severity"], i["diagram"]) for i in dfd.check(m) if i["code"] == "E02"]
        self.assertEqual(e02, [("error", dfd.diagram_title(m, m["diagrams"][0]))])

    def test_child_flow_with_its_own_plaintext_keeps_its_e02(self):
        m = dfd.load(os.path.join(FIX, "inherit_child.json"))
        next(f for f in m["diagrams"][1]["flows"] if f["name"] == "Order")["encrypted"] = False    # its own plaintext annotation
        e02 = sorted((i["severity"], i["diagram"]) for i in dfd.check(m) if i["code"] == "E02")
        self.assertEqual(e02, sorted([("error", dfd.diagram_title(m, m["diagrams"][0])), ("error", dfd.diagram_title(m, m["diagrams"][1]))]))

    def test_accepted_risk_is_inherited_and_noted_once(self):
        m = dfd.load(os.path.join(FIX, "inherit_child.json"))
        risk = "receipt has no card data; owner: shop owner, review 2027-06"
        next(f for f in m["diagrams"][0]["flows"] if f["name"] == "Receipt")["accepted_risk"] = risk
        self.assertEqual(next(f for f in dfd.flatten(m) if f["name"] == "Receipt")["accepted_risk"], risk)   # the child's copy
        notes = [(i["severity"], i["diagram"]) for i in dfd.check(m) if i["code"] == "E02" and "'Receipt'" in i["message"]]
        self.assertEqual(notes, [("info", dfd.diagram_title(m, m["diagrams"][0]))])

    def test_inherited_annotations_are_drawn_on_the_child_page(self):
        m = dfd.load(os.path.join(FIX, "inherit_child.json"))
        self.assertEqual(dfd.to_drawio(m).count("[PII · HTTP · plaintext]"), 2)      # the context flow and the child flow that inherits it

    def test_import_reads_inherited_annotations_back_as_inherited(self):
        m = dfd.load(os.path.join(FIX, "inherit_child.json"))
        with tempfile.TemporaryDirectory() as td:
            path = os.path.join(td, "inherit.drawio")
            with open(path, "w", encoding="utf-8") as fh: fh.write(dfd.to_drawio(m))
            back, _ = dfd.import_drawio([path])
        page = next(d for d in back["diagrams"] if d["expands"] == "0")
        child = next(f for f in page["flows"] if f["name"] == "Order" and f["to"] in page["processes"])
        self.assertEqual([k for k in ("protocol", "auth", "encrypted", "data") if k in child], [])        # not the child's own
        inherited = next(f for f in dfd.flatten(back) if f["name"] == "Order" and f["_d"]["expands"] == "0")
        self.assertEqual((inherited["protocol"], inherited["encrypted"], inherited["data"]), ("HTTP", False, "PII"))

    def test_summary_line_uses_the_singular_for_one(self):
        self.assertTrue(dfd.counts_text("en", "total", 1, 2, 1).startswith("1 error, 2 warnings, 1 note"))
        self.assertTrue(dfd.counts_text("pt", "total", 11, 1, 2).startswith("11 erros, 1 aviso, 2 notas"))

class FourLevels(unittest.TestCase):
    """A fourth page: the decomposition of process 2.1 of the library example. Balanced, drawn and read back without loss."""
    def model(self):
        m = dfd.load(os.path.join(EX, "biblioteca.json"))
        m["diagrams"].append({"expands": "2.1", "processes": {"2.1.1": "Verificar cartão de leitor", "2.1.2": "Obter número de leitor"},
                              "flows": [{"from": "LEI", "to": "2.1.1", "name": "Cartão de leitor"}, {"from": "D2", "to": "2.1.1", "name": "Dados de leitor"},
                                        {"from": "2.1.1", "to": "2.1.2", "name": "Dados validados"}, {"from": "2.1.2", "to": "2.3", "name": "Número de leitor"}]})
        return m

    def test_fourth_level_is_balanced_against_its_parent(self):
        m = self.model()
        self.assertEqual([i["code"] for i in dfd.check(m) if i["severity"] in ("error", "warn")], [])
        m["diagrams"][3]["flows"] = [f for f in m["diagrams"][3]["flows"] if f["name"] != "Número de leitor"]
        self.assertIn("B", "".join(i["code"][0] for i in dfd.check(m) if i["severity"] == "error"))   # the child lost the parent's output

    def test_fourth_level_is_drawn_and_read_back_without_loss(self):
        m = self.model()
        with tempfile.TemporaryDirectory() as td:
            p = os.path.join(td, "four.drawio")
            with open(p, "w", encoding="utf-8") as f: f.write(dfd.to_drawio(m))
            back, _ = dfd.import_drawio([p])
        self.assertEqual([d.get("expands") for d in back["diagrams"]], [None, "0", "2", "2.1"])
        self.assertEqual([len(d["flows"]) for d in back["diagrams"]], [len(d["flows"]) for d in m["diagrams"]])

class EvalCases(unittest.TestCase):
    """evals/<case>/ follows the layout of skill-creator's references/schemas.md. This checks the files only; the
    behaviour is graded by a model run, which is offered to the user (it is billed and uses subagents or Claude Code)."""
    EVALS = os.path.join(ROOT, "evals")
    SETTINGS_KEYS = {"tags", "max_turns", "timeout_seconds", "allowed_tools"}

    def cases(self):
        return sorted(c for c in os.listdir(self.EVALS) if os.path.isdir(os.path.join(self.EVALS, c)))

    def test_every_case_has_a_prompt_a_case_file_and_graders(self):
        self.assertTrue(self.cases())
        for c in self.cases():
            folder = os.path.join(self.EVALS, c)
            self.assertRegex(c, r"^[a-z][a-z0-9-]*$", c)
            self.assertNotIn(c, ("results", "mocks", "node_modules", "files", "true", "false", "null"))
            prompt = open(os.path.join(folder, "prompt.md"), encoding="utf-8").read()
            head = re.match(r"---\n(.*?)\n---\n", prompt, re.S)
            self.assertIsNotNone(head, f"{c}: prompt.md needs a settings block")
            keys = {line.split(":", 1)[0] for line in head.group(1).splitlines() if ":" in line}
            self.assertEqual(keys, self.SETTINGS_KEYS, c)
            body = prompt[head.end():].strip()
            self.assertTrue(body, f"{c}: empty prompt")
            case = open(os.path.join(folder, "case.yaml"), encoding="utf-8").read()
            self.assertRegex(case, r'schema_version: "1\.1"', c)
            self.assertRegex(case, rf"(?m)^name: {re.escape(c)}$", c)
            self.assertIn("expected_outcome: |", case, c)
            graders = sorted(os.listdir(os.path.join(folder, "graders")))
            self.assertTrue(graders, f"{c}: a case with no grader fails to load")
            for g in graders:
                text = open(os.path.join(folder, "graders", g), encoding="utf-8").read()
                self.assertRegex(g, r"^\d\d-[a-z0-9-]+\.md$", g)
                self.assertTrue(text.startswith("---\ntype: llm\nfocus: trace\nweight: 1\n---\n"), f"{c}/{g}")
                self.assertTrue(text.split("---\n", 2)[2].strip(), f"{c}/{g}: empty statement")

    def test_input_files_are_named_and_placed_by_a_script(self):
        for c in self.cases():
            folder = os.path.join(self.EVALS, c)
            prompt = open(os.path.join(folder, "prompt.md"), encoding="utf-8").read()
            named = re.findall(r"^Input files: (.+)$", prompt, re.M)
            if not named: continue
            for name in (n.strip() for n in named[0].split(",")):
                self.assertTrue(os.path.isfile(os.path.join(folder, "files", name)), f"{c}: {name} missing")
            self.assertTrue(os.access(os.path.join(folder, "place-files.sh"), os.X_OK), c)
            self.assertIn("scaffold_script: place-files.sh", open(os.path.join(folder, "case.yaml"), encoding="utf-8").read())

class PreviewCli(unittest.TestCase):
    """preview.py --offline calls the draw.io desktop CLI once per page with the page number and the scale. The
    real CLI is not installed on the author's machine, so a stand-in records its arguments (the real export is untested)."""
    def test_offline_export_calls_the_cli_once_per_page_with_scale(self):
        with tempfile.TemporaryDirectory() as td:
            bindir = os.path.join(td, "bin"); os.mkdir(bindir)
            log = os.path.join(td, "calls.txt")
            fake = os.path.join(bindir, "drawio")
            with open(fake, "w", encoding="utf-8") as f:
                f.write('#!/bin/sh\necho "$@" >> "%s"\nprev=""\nfor a in "$@"; do\n  if [ "$prev" = "-o" ]; then : > "$a"; fi\n'
                        '  prev="$a"\ndone\n' % log)
            os.chmod(fake, 0o755)
            src = os.path.join(td, "d.drawio")
            with open(os.path.join(EX, "webshop.drawio"), "rb") as f: data = f.read()
            with open(src, "wb") as f: f.write(data)
            env = dict(os.environ, PATH=bindir + os.pathsep + os.environ.get("PATH", ""))
            out = os.path.join(td, "out")
            r = subprocess.run([sys.executable, os.path.join(ROOT, "scripts", "preview.py"), "--offline", src,
                                "-o", out, "--scale", "2"], env=env, capture_output=True, text=True, timeout=120)
            self.assertEqual(r.returncode, 0, r.stderr)
            calls = open(log, encoding="utf-8").read().splitlines()
            self.assertEqual(len(calls), 2)                      # examples/webshop.drawio has two pages
            self.assertIn("-p 0 -s 2.0", calls[0])
            self.assertIn("-p 1 -s 2.0", calls[1])
            self.assertTrue(all("-x -f png" in c for c in calls))
            self.assertTrue(os.path.exists(os.path.join(out, "page1.png")))

class Refine(unittest.TestCase):
    """layout --refine starts from saved positions and never returns a worse page (strict improvements only)."""
    def test_refinement_never_makes_a_page_worse_and_keeps_its_elements(self):
        m = dfd.load(os.path.join(EX, "biblioteca.json"))
        di = 2                                                    # a small saved page (9 flows) keeps the test fast
        pos = {k: list(v) for k, v in m["diagrams"][di]["positions"].items()}
        cur, met_before, met_after = dfd.refine_positions(m, di, pos, budget=4, workers=2, log=lambda *_: None)
        self.assertEqual(set(cur), set(pos))
        self.assertLessEqual(dfd.layout_rank(met_after, cur, True), dfd.layout_rank(met_before, pos, True))
        self.assertLessEqual(met_after["crossings"], met_before["crossings"])   # a move never adds a crossing

    def test_a_move_that_puts_two_shapes_on_each_other_is_refused(self):
        m = dfd.load(os.path.join(EX, "biblioteca.json"))
        d = m["diagrams"][1]
        x, y = list(d["positions"])[:2]
        ok = {x: [100, 100], y: [100 + 1000, 100]}
        clash = {x: [100, 100], y: [110, 110]}
        self.assertTrue(dfd._shapes_apart(m, d, ok, y))
        self.assertFalse(dfd._shapes_apart(m, d, clash, y))

class ZoneOutlines(unittest.TestCase):
    def test_a_label_box_touches_an_outline_only_when_a_side_is_crossed(self):
        rect = (0, 0, 100, 100)
        self.assertTrue(dfd._box_on_outline((90, 40, 120, 60), rect))      # crosses the right side
        self.assertFalse(dfd._box_on_outline((20, 20, 60, 60), rect))      # inside, no side touched
        self.assertFalse(dfd._box_on_outline((200, 200, 220, 220), rect))  # outside

    def test_context_labels_do_not_sit_on_a_trust_zone_outline(self):
        m = dfd.load(os.path.join(EX, "webshop.json"))
        dfd.to_drawio(m)
        self.assertEqual(m["diagrams"][0]["_metrics"]["labels_on_zone_lines"], 0)


class EntitiesOutside(unittest.TestCase):
    def test_arranged_entities_sit_on_the_outside_of_the_page(self):
        m = dfd.load(os.path.join(EX, "biblioteca.json"))      # level 1: LEI used to land in the middle
        m["diagrams"][1].pop("positions", None)
        pos, _, _ = dfd.arrange(m, 1, None, iters=8000, seed=3)
        self.assertEqual(dfd.entities_inside(m, 1, pos), [])


if __name__ == "__main__":
    unittest.main()

class CheckMessageLanguages(unittest.TestCase):
    LANGS = ("en", "ru", "pt")
    BLACK_HOLE = os.path.join(HERE, "fixtures", "mutations", "05_black_hole.json")

    @staticmethod
    def placeholders(text):
        return sorted(set(re.findall(r"\{(\w+)\}", text)))

    def test_every_message_has_every_language(self):
        for key, t in dfd_i18n.MSG.items():
            for lang in self.LANGS:
                self.assertIn(lang, t, key)

    def test_placeholders_match_across_languages(self):
        for key, t in dfd_i18n.MSG.items():
            for lang in self.LANGS:
                self.assertEqual(self.placeholders(t[lang]), self.placeholders(t["en"]), (key, lang))

    def run_report(self, lang):
        m = dfd.load(self.BLACK_HOLE)
        m["lang"] = lang
        issues = dfd.check(m)
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            dfd.print_report(m, issues)
        return issues, buf.getvalue()

    def test_ru_model_prints_russian_messages(self):
        issues, out = self.run_report("ru")
        r06 = [i for i in issues if i["code"] == "R06"]
        self.assertTrue(r06)
        for i in r06:
            self.assertIn("«чёрная дыра»", i["message"])
        self.assertIn("ОШИБКИ", out)
        self.assertIn("«чёрная дыра»", out)

    def test_pt_model_prints_portuguese_messages(self):
        issues, out = self.run_report("pt")
        r06 = [i for i in issues if i["code"] == "R06"]
        self.assertTrue(r06)
        for i in r06:
            self.assertIn("buraco negro", i["message"])
        self.assertIn("ERROS", out)

    def test_en_model_prints_english_messages(self):
        issues, out = self.run_report("en")
        r06 = [i for i in issues if i["code"] == "R06"]
        self.assertTrue(r06)
        for i in r06:
            self.assertIn("black hole", i["message"])
        self.assertIn("ERRORS", out)

    def test_unknown_language_falls_back_to_english(self):
        issues, _ = self.run_report("es")
        self.assertTrue(any("black hole" in i["message"] for i in issues if i["code"] == "R06"))
