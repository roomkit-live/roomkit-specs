from __future__ import annotations

import json
import unittest
from pathlib import Path

from jsonschema import Draft202012Validator


ROOT = Path(__file__).resolve().parents[1]


class SchemaTests(unittest.TestCase):
    def test_nonstreaming_models_reject_stream_only_rounds(self) -> None:
        schema = json.loads((ROOT / "scenario.schema.json").read_text())
        validator = Draft202012Validator(schema)
        fixture = (
            ROOT
            / "scenarios/tasks/the-repeat-guard-holds-on-delegate-task-without-streaming.json"
        )
        scenario = json.loads(fixture.read_text())
        self.assertTrue(validator.is_valid(scenario))
        for field in (
            "deltas",
            "thinking",
            "stream",
            "done",
            "failure_after_calls",
            "failure_after_done",
        ):
            with self.subTest(field=field):
                scenario = json.loads(fixture.read_text())
                scenario["setup"]["channels"][1]["model"]["rounds"][0][field] = (
                    False
                    if field in ("done", "failure_after_calls", "failure_after_done")
                    else []
                )
                self.assertFalse(validator.is_valid(scenario))
        for field, value in (
            ("fails", "broken"),
            ("refuses", {"status": 500, "message": "broken"}),
        ):
            with self.subTest(field=field):
                scenario = json.loads(fixture.read_text())
                scenario["setup"]["channels"][1]["model"]["rounds"][0] = {
                    "whole_response": {},
                    field: value,
                }
                self.assertFalse(validator.is_valid(scenario))
        for flag in (None, 0, "false", []):
            with self.subTest(flag=flag):
                scenario = json.loads(fixture.read_text())
                scenario["setup"]["channels"][1]["model"]["streaming"] = flag
                self.assertFalse(validator.is_valid(scenario))

    def test_metadata_patch_requires_a_text_room_id(self) -> None:
        schema = json.loads((ROOT / "scenario.schema.json").read_text())
        validator = Draft202012Validator(schema)
        fixture = (
            ROOT
            / "scenarios/tasks"
            / (
                "a-background-worker-keeps-its-turns-task-boundary-after-a-store-patch.json"
            )
        )
        for room_id in (7, None, [], {}, "call", "$r1"):
            with self.subTest(room_id=room_id):
                scenario = json.loads(fixture.read_text())
                patch = next(
                    step
                    for step in scenario["steps"]
                    if step.get("call") == "store.patch_room_metadata"
                )
                patch["room_id"] = room_id
                self.assertEqual(validator.is_valid(scenario), isinstance(room_id, str))

    def test_identity_store_calls_require_their_arguments(self) -> None:
        schema = json.loads((ROOT / "scenario.schema.json").read_text())
        validator = Draft202012Validator(schema)
        fixture = (
            ROOT
            / "scenarios/store"
            / "an-address-belongs-to-one-identity-of-an-organization-per-channel-type.json"
        )
        participants = (
            ROOT
            / "scenarios/store"
            / "a-participant-id-the-room-has-is-refused-and-an-update-rewrites-a-record.json"
        )
        for path in (fixture, participants):
            self.assertTrue(validator.is_valid(json.loads(path.read_text())))
        for call, required in (
            ("store.update_participant", ("participant",)),
            ("store.create_identity", ("identity",)),
            ("store.get_identity", ("identity_id",)),
            ("store.resolve_identity", ("channel_type", "address")),
            ("store.link_address", ("identity_id", "channel_type", "address")),
            ("store.unlink_address", ("identity_id", "channel_type", "address")),
        ):
            for argument in required:
                with self.subTest(call=call, argument=argument):
                    source = participants if call == "store.update_participant" else fixture
                    scenario = json.loads(source.read_text())
                    step = next(s for s in scenario["steps"] if s.get("call") == call)
                    del step[argument]
                    self.assertFalse(validator.is_valid(scenario))
        for error, valid in (
            ("address_linked", True),
            ("participant_exists", True),
            ("address_taken", False),
        ):
            with self.subTest(error=error):
                scenario = json.loads(fixture.read_text())
                scenario["steps"][0]["expect"] = {"error": error}
                self.assertEqual(validator.is_valid(scenario), valid)

    def test_room_store_calls_require_their_arguments(self) -> None:
        schema = json.loads((ROOT / "scenario.schema.json").read_text())
        validator = Draft202012Validator(schema)
        store = ROOT / "scenarios/store"
        fixtures = {
            "store.update_room": "a-room-update-writes-the-whole-record-and-keeps-the-counters-the-store-holds",
            "store.advance_delivered_index": "the-delivered-index-reads-minus-one-until-a-compare-and-set-moves-it",
            "store.set_private_state": "a-room-s-private-state-is-kept-apart-from-its-metadata-and-goes-with-the-room",
            "store.find_room_id_by_binding": "a-binding-finds-the-newest-room-naming-the-sender-on-its-channel",
            "store.get_binding": "a-binding-is-read-by-its-room-and-channel-and-listed-in-the-order-first-added",
            "store.delete_participant": "a-participant-deleted-from-its-room-is-no-longer-listed-there",
            "store.add_observation": "an-observation-added-is-listed-with-its-room-s",
        }
        required = {
            "store.update_room": ("room",),
            "store.advance_delivered_index": ("room_id", "index"),
            "store.set_private_state": ("room_id", "key", "value"),
            "store.find_room_id_by_binding": ("channel_id", "participant_id"),
            "store.get_binding": ("room_id", "channel_id"),
            "store.delete_participant": ("room_id", "participant_id"),
            "store.add_observation": ("observation",),
        }
        for call, name in fixtures.items():
            path = store / f"{name}.json"
            self.assertTrue(validator.is_valid(json.loads(path.read_text())))
            for argument in required[call]:
                with self.subTest(call=call, argument=argument):
                    scenario = json.loads(path.read_text())
                    step = next(s for s in scenario["steps"] if s.get("call") == call)
                    del step[argument]
                    self.assertFalse(validator.is_valid(scenario))
        finder = store / f"{fixtures['store.find_room_id_by_binding']}.json"
        for room_filter, valid in (
            ({"statuses": ["active"], "organization_id": "org-a"}, True),
            ({}, True),
            (None, True),
            ({"status": "active"}, False),
            ({"statuses": ["shut"]}, False),
            ("active", False),
        ):
            with self.subTest(room_filter=room_filter):
                scenario = json.loads(finder.read_text())
                step = next(
                    s for s in scenario["steps"] if s.get("call") == "store.find_room_id_by_binding"
                )
                step["room_filter"] = room_filter
                self.assertEqual(validator.is_valid(scenario), valid)
        found = store / "rooms-are-found-by-organization-status-and-metadata.json"
        for status, valid in (("closed", True), (None, True), ("shut", False)):
            with self.subTest(status=status):
                scenario = json.loads(found.read_text())
                step = next(s for s in scenario["steps"] if s.get("status") == "closed")
                step["status"] = status
                self.assertEqual(validator.is_valid(scenario), valid)
        created = store / "a-room-is-created-once-under-its-id-and-the-room-it-holds-is-kept.json"
        for error, valid in (
            ("room_exists", True),
            ("event_index_taken", True),
            ("room_taken", False),
        ):
            with self.subTest(error=error):
                scenario = json.loads(created.read_text())
                scenario["steps"][1]["expect"] = {"error": error}
                self.assertEqual(validator.is_valid(scenario), valid)

    def test_feature_requirements_are_known_nonempty_unique_names(self) -> None:
        schema = json.loads((ROOT / "scenario.schema.json").read_text())
        validator = Draft202012Validator(schema)
        scenario = {
            "id": "media/example",
            "title": "Example",
            "rules": ["§9.2"],
            "steps": [{"idle": True}],
        }
        self.assertTrue(validator.is_valid(scenario))
        for required, valid in (
            (["message_session", "protocol_trace"], True),
            (["scoring"], True),
            (["realtime", "realtime_pipeline"], True),
            (["realtime_pipeline"], False),
            (["unknown"], False),
            (["voice", "voice"], False),
            ([], False),
            ("video", False),
        ):
            with self.subTest(required=required):
                candidate = {**scenario, "requires_features": required}
                self.assertEqual(validator.is_valid(candidate), valid)

    def test_stt_calls_require_the_provider_feature_at_any_depth(self) -> None:
        validator = Draft202012Validator(json.loads((ROOT / "scenario.schema.json").read_text()))
        step = {"call": "stt.transcribe_stream", "reply": {"text": "hello"}}
        hook = {"name": "observer", "trigger": "before_broadcast", "reactions": [{"do": [step]}]}
        base = {"id": "stt/example", "title": "Example", "rules": ["§12.2"],
                "steps": [{"idle": True}]}
        for fields in ({"steps": [step]}, {"steps": [{"concurrent": [step, step]}]},
                       {"setup": {"hooks": [hook]}}):
            scenario = {**base, **fields}
            self.assertFalse(validator.is_valid(scenario))
            self.assertTrue(validator.is_valid({**scenario, "requires_features": ["stt_provider"]}))
        payload = {"call": "create_room", "room": {"id": "r", "metadata": step}}
        self.assertTrue(validator.is_valid({**base, "steps": [payload]}))

    def test_any_realtime_channel_pipeline_requires_the_feature(self) -> None:
        validator = Draft202012Validator(json.loads((ROOT / "scenario.schema.json").read_text()))
        channel = {"id": "rt", "type": "realtime_voice", "realtime": {"pipeline": {}}}
        register = {"call": "register_channel", "channel": channel}
        create = {"call": "create_room", "room": {"id": "r"}}
        hook = {"name": "observer", "trigger": "before_broadcast", "reactions": [{"do": [register]}]}
        base = {
            "id": "realtime/example", "title": "Example", "rules": ["§12.4"],
            "steps": [{"idle": True}],
        }
        for location, fields in (
            ("setup", {"setup": {"channels": [channel]}}),
            ("register", {"steps": [register]}),
            ("concurrent", {"steps": [{"concurrent": [register, create]}]}),
            ("reaction", {"setup": {"hooks": [hook]}}),
        ):
            with self.subTest(location=location):
                scenario = {**base, **fields, "requires_features": ["realtime"]}
                self.assertFalse(validator.is_valid(scenario))
                scenario["requires_features"].append("realtime_pipeline")
                self.assertTrue(validator.is_valid(scenario))
        # A payload may contain the same JSON without declaring a channel.
        payload = {"call": "create_room", "room": {"id": "r", "metadata": register}}
        self.assertTrue(validator.is_valid({**base, "steps": [payload]}))

    def test_requirements_cite_unique_unit_ids(self) -> None:
        schema = json.loads((ROOT / "scenario.schema.json").read_text())
        validator = Draft202012Validator(schema)
        fixture = (
            ROOT
            / "scenarios/orchestration"
            / "a-conversation-state-is-saved-only-in-a-room-the-store-holds.json"
        )
        for requirements, valid in (
            (["RK-10.4-003"], True),
            (["RK-10.4-003", "RK-A.2-001"], True),
            ([], False),
            (["RK-10.4-003", "RK-10.4-003"], False),
            (["§10.4"], False),
            (["RK-10.4-3"], False),
            ("RK-10.4-003", False),
        ):
            with self.subTest(requirements=requirements):
                scenario = json.loads(fixture.read_text())
                scenario["requirements"] = requirements
                self.assertEqual(validator.is_valid(scenario), valid)

    def test_a_channel_on_its_type_s_addressing_takes_no_scripted_addresses(self) -> None:
        schema = json.loads((ROOT / "scenario.schema.json").read_text())
        validator = Draft202012Validator(schema)
        fixture = ROOT / "scenarios/routing/a-number-written-with-plus-or-00-is-international.json"
        for extra, valid in (
            ({}, True),
            ({"addressing": {"country_code": "+33"}}, True),
            ({"recipient_key": "phone_number"}, False),
            ({"addresses": {}}, False),
            ({"model": {"rounds": []}}, False),
            ({"type": "host"}, False),
            ({"addressing": {"country_code": 33}}, False),
            ({"addressing": {"recipient_key": "phone_number"}}, False),
        ):
            with self.subTest(extra=extra):
                scenario = json.loads(fixture.read_text())
                scenario["setup"]["channels"][0].update(extra)
                self.assertEqual(validator.is_valid(scenario), valid)

    def test_addressing_of_normalize_names_a_type_and_an_address(self) -> None:
        schema = json.loads((ROOT / "scenario.schema.json").read_text())
        validator = Draft202012Validator(schema)
        fixture = ROOT / "scenarios/rooms/a-country-code-that-is-none-is-refused.json"
        for drop, valid in ((None, True), ("channel_type", False), ("address", False)):
            with self.subTest(drop=drop):
                scenario = json.loads(fixture.read_text())
                step = next(
                    step
                    for step in scenario["steps"]
                    if step.get("call") == "addressing_of.normalize"
                )
                if drop is not None:
                    del step[drop]
                self.assertEqual(validator.is_valid(scenario), valid)

    def test_an_mcp_tool_answers_with_returns_or_content_and_a_process_server_needs_a_label(
        self,
    ) -> None:
        schema = json.loads((ROOT / "scenario.schema.json").read_text())
        validator = Draft202012Validator(schema)
        fixture = (
            ROOT
            / "scenarios/mcp"
            / "a-command-s-server-starts-on-connect-with-its-arguments-as-a-list-and-stops-on-disconnect.json"
        )
        for answer, label, valid in (
            ({"returns": "found"}, True, True),
            ({"content": [{"type": "text", "text_chars": 3}]}, True, True),
            ({"returns": "found", "content": []}, True, False),
            ({}, True, False),
            ({"returns": "found"}, False, False),
        ):
            with self.subTest(answer=answer, label=label):
                scenario = json.loads(fixture.read_text())
                server = scenario["setup"]["channels"][1]["mcp_servers"][0]
                tool = server["tools"][0]
                tool.pop("returns")
                tool.update(answer)
                if not label:
                    server.pop("label")
                self.assertEqual(validator.is_valid(scenario), valid)

    def test_an_acp_channel_given_both_reaches_needs_its_process(self) -> None:
        schema = json.loads((ROOT / "scenario.schema.json").read_text())
        validator = Draft202012Validator(schema)
        fixture = ROOT / "scenarios/acp/a-channel-takes-a-command-or-a-transport-never-both.json"
        for acp, valid in (
            ({"cwd": "/", "process": {"args": [], "says": "x"}, "reach": "both"}, True),
            ({"cwd": "/", "agent": {}, "reach": "both"}, False),
            ({"cwd": "/", "agent": {}, "reach": "neither"}, True),
            ({"cwd": "/"}, False),
            ({"cwd": "/", "process": {"args": []}}, False),
        ):
            with self.subTest(acp=acp):
                scenario = json.loads(fixture.read_text())
                scenario["steps"][0]["channel"]["acp"] = acp
                self.assertEqual(validator.is_valid(scenario), valid)

    def test_an_mcp_tool_says_is_error_with_a_boolean(self) -> None:
        schema = json.loads((ROOT / "scenario.schema.json").read_text())
        validator = Draft202012Validator(schema)
        fixture = (
            ROOT / "scenarios/mcp/an-is-error-result-is-a-failure-never-a-refusal-non-streaming.json"
        )
        for is_error, valid in ((True, True), (False, True), (None, True), ("yes", False)):
            with self.subTest(is_error=is_error):
                scenario = json.loads(fixture.read_text())
                tool = scenario["setup"]["channels"][1]["mcp_servers"][0]["tools"][0]
                tool.pop("is_error")
                if is_error is not None:
                    tool["is_error"] = is_error
                self.assertEqual(validator.is_valid(scenario), valid)

    def test_a_report_claimed_before_its_gate_needs_the_gate(self) -> None:
        schema = json.loads((ROOT / "scenario.schema.json").read_text())
        validator = Draft202012Validator(schema)
        fixture = (
            ROOT
            / "scenarios/tools"
            / "a-call-cut-after-its-report-keeps-its-end-row-cancelled-non-streaming.json"
        )
        for mode, gate, valid in (
            ("claim_then_gate", "claimed", True),
            ("claim_then_gate", None, False),
            ("matching", None, True),
            ("claimed_first", "claimed", False),
        ):
            with self.subTest(mode=mode, gate=gate):
                scenario = json.loads(fixture.read_text())
                tool = scenario["setup"]["channels"][1]["tools"][0]
                tool["report_claim_probe"] = mode
                tool.pop("gate")
                if gate is not None:
                    tool["gate"] = gate
                self.assertEqual(validator.is_valid(scenario), valid)

    def test_caller_and_reader_controls_require_their_labels_and_gates(self) -> None:
        schema = json.loads((ROOT / "scenario.schema.json").read_text())
        validator = Draft202012Validator(schema)
        fixture = ROOT / "scenarios/streaming/a-gated-reader-leaves-while-its-pulled-call-runs.json"
        for step in (
            {"cancel": True},
            {"close_while_pending": "turn"},
            {"wait_for": "end", "pending": False},
            {"wait_for": "end", "after": ["tool"]},
        ):
            with self.subTest(step=step):
                scenario = json.loads(fixture.read_text())
                scenario["steps"][0] = step
                self.assertFalse(validator.is_valid(scenario))
        for missing in ("running", "closed"):
            with self.subTest(missing=missing):
                scenario = json.loads(fixture.read_text())
                reaction = scenario["setup"]["channels"][0]["deliver_stream"][0]
                del reaction["close_while_reading"][missing]
                self.assertFalse(validator.is_valid(scenario))

    def test_an_under_lock_step_names_its_room_and_waits_for_each_call(self) -> None:
        schema = json.loads((ROOT / "scenario.schema.json").read_text())
        validator = Draft202012Validator(schema)
        fixture = (
            ROOT
            / "scenarios/reentrancy"
            / "each-call-under-a-lock-the-host-holds-draws-on-a-budget-of-its-own.json"
        )
        call = {"call": "get_room", "room_id": "room-1"}
        for step, valid in (
            ({"under_lock": "room-1", "do": [call]}, True),
            ({"under_lock": "room-1", "do": []}, False),
            ({"under_lock": "room-1"}, False),
            ({"do": [call]}, False),
            ({"under_lock": "room-1", "do": [{**call, "background": True, "as": "x"}]}, False),
            ({"under_lock": "room-1", "do": [call], "waiters": 1}, False),
            ({"under_lock": "room-1", "do": [call], "until": "delivered"}, True),
            ({"under_lock": "room-1", "do": [call], "until": 1}, False),
        ):
            with self.subTest(step=step):
                scenario = json.loads(fixture.read_text())
                scenario["steps"][0] = step
                self.assertEqual(validator.is_valid(scenario), valid)

    def test_a_store_fault_names_store_operations_and_fails_or_holds(self) -> None:
        schema = json.loads((ROOT / "scenario.schema.json").read_text())
        validator = Draft202012Validator(schema)
        fixture = (
            ROOT
            / "scenarios/inbound"
            / "a-set-s-record-the-store-fails-to-write-changes-nothing-the-call-reports.json"
        )
        for step, valid in (
            ({"store_fault": "commit_event", "fail": "down"}, True),
            ({"store_fault": "commit_event", "gate": "g"}, True),
            ({"store_fault": "commit_event", "gate": "g", "fail": "down"}, True),
            ({"store_fault": ["room_exists", "load_room_context"], "gate": "g"}, True),
            ({"store_fault": "get_room", "room_id": "$r1", "gate": "g"}, True),
            ({"store_fault": "add_participant", "gate": "g", "in_place": True}, True),
            ({"store_fault": "add_participant", "in_place": True}, False),
            ({"store_fault": "add_participant", "gate": "g", "fail": "x", "in_place": True}, False),
            ({"store_fault": "add_participant", "gate": "g", "in_place": False}, False),
            ({"store_fault": "commit_event"}, False),
            ({"store_fault": "commit_event", "fail": ""}, False),
            ({"store_fault": "find_room_ids_by_channel", "gate": "g"}, False),
            ({"store_fault": ["room_exists"], "gate": "g"}, False),
            ({"store_fault": ["get_room", "get_room"], "gate": "g"}, False),
            ({"store_fault": "commit_event", "fail": "down", "times": 2}, False),
        ):
            with self.subTest(step=step):
                scenario = json.loads(fixture.read_text())
                scenario["steps"][0] = step
                self.assertEqual(validator.is_valid(scenario), valid)
        scenario = json.loads(fixture.read_text())
        scenario["setup"]["kit"]["store_faults"] = False
        self.assertFalse(validator.is_valid(scenario))

    def test_a_hook_is_named_or_labelled_and_left_unnamed(self) -> None:
        schema = json.loads((ROOT / "scenario.schema.json").read_text())
        validator = Draft202012Validator(schema)
        fixture = (
            ROOT
            / "scenarios/hooks"
            / "two-hooks-registered-without-a-name-take-names-unique-among-the-kit-s.json"
        )
        for members, valid in (
            ({"as": "first"}, True),
            ({"name": "first"}, True),
            ({"name": "first", "as": "first"}, False),
            ({}, False),
            ({"as": "First-hook"}, False),
        ):
            with self.subTest(members=members):
                scenario = json.loads(fixture.read_text())
                hook = scenario["setup"]["hooks"][0]
                del hook["as"]
                hook.update(members)
                self.assertEqual(validator.is_valid(scenario), valid)
                room = json.loads(
                    (
                        ROOT
                        / "scenarios/hooks"
                        / "two-room-hooks-registered-without-a-name-take-names-unique-among-the-room-s.json"
                    ).read_text()
                )
                added = room["steps"][0]["hook"]
                del added["as"]
                added.update(members)
                self.assertEqual(validator.is_valid(room), valid)

    def test_a_spawned_task_takes_a_gate_a_delay_actions_and_an_after_gate(self) -> None:
        schema = json.loads((ROOT / "scenario.schema.json").read_text())
        validator = Draft202012Validator(schema)
        fixture = (
            ROOT
            / "scenarios/reentrancy"
            / "a-locked-hook-s-task-calling-while-its-body-runs-commits-ahead-of-the-event.json"
        )
        for extra, valid in (
            ({}, True),
            ({"delay_ms": 0}, True),
            ({"delay_ms": -1}, False),
            ({"fail": "boom"}, False),
            ({"after_turn": []}, False),
            ({"do": [{"call": "no_such_call"}]}, False),
        ):
            with self.subTest(extra=extra):
                scenario = json.loads(fixture.read_text())
                scenario["setup"]["hooks"][0]["reactions"][0]["spawn"].update(extra)
                self.assertEqual(validator.is_valid(scenario), valid)

    def test_an_on_tool_call_hook_returns_a_bare_missing_payload_alone(self) -> None:
        schema = json.loads((ROOT / "scenario.schema.json").read_text())
        validator = Draft202012Validator(schema)
        fixture = (
            ROOT
            / "scenarios/tools/a-modify-with-no-tool-call-event-keeps-the-previous-hook-s-rewrite.json"
        )
        for invalid, extra, valid in (
            ({"kind": "missing_payload"}, {}, True),
            ({"kind": "no_result"}, {}, False),
            ({"kind": "missing_payload", "tasks": []}, {}, False),
            ({"kind": "missing_payload"}, {"execution": "async"}, False),
            ({"kind": "missing_payload"}, {"trigger": "before_tool_use"}, False),
        ):
            with self.subTest(invalid=invalid, extra=extra):
                scenario = json.loads(fixture.read_text())
                hook = next(h for h in scenario["setup"]["hooks"] if h["name"] == "broken")
                hook["reactions"][0]["invalid_result"] = invalid
                hook.update(extra)
                self.assertEqual(validator.is_valid(scenario), valid)

    def test_a_hook_below_the_kit_names_its_room_and_its_hook(self) -> None:
        schema = json.loads((ROOT / "scenario.schema.json").read_text())
        validator = Draft202012Validator(schema)
        fixture = (
            ROOT
            / "scenarios/hooks/a-hook-registered-below-the-kit-ends-with-the-room-s-creation.json"
        )
        for call in ("hook_engine.add_room_hook", "kit_executor.add_owner_room_hook"):
            for drop, valid in ((None, True), ("room_id", False), ("hook", False)):
                with self.subTest(call=call, drop=drop):
                    scenario = json.loads(fixture.read_text())
                    step = next(s for s in scenario["steps"] if s.get("call") == call)
                    if drop is not None:
                        del step[drop]
                    self.assertEqual(validator.is_valid(scenario), valid)

    def test_predicate_workers_cannot_also_advertise_hosts(self) -> None:
        schema = json.loads((ROOT / "scenario.schema.json").read_text())
        validator = Draft202012Validator(schema)
        fixture = ROOT / "scenarios/executors/owners-use-a-predicate-worker-only-on-its-process.json"
        scenario = json.loads(fixture.read_text())
        self.assertTrue(validator.is_valid(scenario))
        worker = scenario["setup"]["executors"][0]
        worker["hosts"] = ["coder"]
        self.assertFalse(validator.is_valid(scenario))
        del worker["host_predicate"]
        self.assertTrue(validator.is_valid(scenario))
        del worker["hosts"]
        self.assertTrue(validator.is_valid(scenario))

    def test_an_executor_s_hook_is_named(self) -> None:
        schema = json.loads((ROOT / "scenario.schema.json").read_text())
        validator = Draft202012Validator(schema)
        fixture = ROOT / "scenarios/executors/a-channel-call-runs-on-the-executor-holding-the-room.json"
        for member in ("hooks", "room_hooks"):
            for label, valid in (("name", True), ("as", False)):
                with self.subTest(member=member, label=label):
                    scenario = json.loads(fixture.read_text())
                    hook = {label: "audit", "trigger": "on_tool_call"}
                    scenario["setup"]["executors"][0][member] = [hook]
                    self.assertEqual(validator.is_valid(scenario), valid)

    def test_a_scripted_video_detection_names_its_frame(self) -> None:
        validator = Draft202012Validator(json.loads((ROOT / "scenario.schema.json").read_text()))
        fixture = ROOT / "scenarios/video/a-frame-filter-reports-its-detection.json"
        scenario = json.loads(fixture.read_text())
        self.assertTrue(validator.is_valid(scenario))
        del scenario["steps"][0]["detections"][0]["frame_sequence"]
        self.assertFalse(validator.is_valid(scenario))

    def test_voice_synthesis_mode_and_capabilities_are_independent(self) -> None:
        validator = Draft202012Validator(json.loads((ROOT / "scenario.schema.json").read_text()))
        fixture = ROOT / "scenarios/voice/tts-mode-automatic.json"
        for mode in ("auto", "batch", "native", "adapted"):
            with self.subTest(mode=mode):
                scenario = json.loads(fixture.read_text())
                step = scenario["steps"][0]
                step.update(stt_mode="auto", tts_mode=mode)
                step["tts"].update(supports_streaming_input=mode == "native")
                self.assertTrue(validator.is_valid(scenario))
        for field, value in (
            ("tts_mode", "streaming"),
            ("supports_sentence_synthesis", "yes"),
            ("inline_clip", 123),
        ):
            with self.subTest(field=field):
                scenario = json.loads(fixture.read_text())
                step = scenario["steps"][0]
                target = step if field == "tts_mode" else step["tts"]
                target[field] = value
                self.assertFalse(validator.is_valid(scenario))

    def test_recognition_mode_and_provider_capabilities_are_independent(self) -> None:
        validator = Draft202012Validator(json.loads((ROOT / "scenario.schema.json").read_text()))
        fixture = ROOT / "scenarios/voice/stt-mode-automatic-previews.json"
        for mode in ("auto", "native", "batch", "adapted"):
            with self.subTest(mode=mode):
                scenario = json.loads(fixture.read_text())
                step = scenario["steps"][0]
                step["stt_mode"] = mode
                step["stt"].update(supports_streaming=mode == "native", supports_batch_previews=False)
                self.assertTrue(validator.is_valid(scenario))

    def test_a_scripted_recognizer_replaces_the_transcripts_and_scripts_its_streams(
        self,
    ) -> None:
        validator = Draft202012Validator(json.loads((ROOT / "scenario.schema.json").read_text()))
        fixture = (
            ROOT
            / "scenarios/voice/a-kept-stream-carries-turn-after-turn-until-the-provider-ends-it.json"
        )
        self.assertTrue(validator.is_valid(json.loads(fixture.read_text())))
        changes = (
            lambda step: step.update(transcripts=["hello"]),
            lambda step: step["stt"]["streams"][0].update(then="close"),
            lambda step: step["stt"]["streams"][0]["results"][0].pop("text"),
            lambda step: step["stt"]["streams"][0]["results"][0].update(
                segments=[{"text": "who"}]
            ),
            lambda step: step["stt"].update(supports_streaming="true"),
            lambda step: step["stt"].update(supports_batch_previews=1),
            lambda step: step["stt"].update(unrecognized_capability=True),
            lambda step: step.update(stt_mode="streaming"),
            lambda step: step.update(turns=[True], turn_decisions=[{"is_complete": True}]),
            lambda step: step.update(turn_decisions=[{"suggested_wait_ms": 10}]),
        )
        for index, change in enumerate(changes):
            with self.subTest(change=index):
                scenario = json.loads(fixture.read_text())
                change(scenario["steps"][0])
                self.assertFalse(validator.is_valid(scenario))

    def test_a_diarization_result_attributes_the_audio_to_nobody_as_null(self) -> None:
        validator = Draft202012Validator(json.loads((ROOT / "scenario.schema.json").read_text()))
        fixture = ROOT / "scenarios/voice/a-stage-result-naming-nobody-changes-no-speaker.json"
        scenario = json.loads(fixture.read_text())
        self.assertIn(None, [s["speaker_id"] for s in scenario["steps"][0]["speakers"]])
        self.assertTrue(validator.is_valid(scenario))
        scenario["steps"][0]["speakers"][0]["speaker_id"] = 7
        self.assertFalse(validator.is_valid(scenario))

    def test_the_kit_s_close_grace_is_a_positive_whole_number_of_ms(self) -> None:
        schema = json.loads((ROOT / "scenario.schema.json").read_text())
        validator = Draft202012Validator(schema)
        fixture = (
            ROOT
            / "scenarios/delivery"
            / "a-turn-still-open-once-the-close-s-grace-is-over-is-given-up.json"
        )
        for grace, valid in ((200, True), (1, True), (0, False), (1.5, False), ("200", False)):
            with self.subTest(grace=grace):
                scenario = json.loads(fixture.read_text())
                scenario["setup"]["kit"]["close_grace_ms"] = grace
                self.assertEqual(validator.is_valid(scenario), valid)

    def test_the_kit_s_close_is_cut_at_a_gate_and_its_store_has_an_owner(self) -> None:
        schema = json.loads((ROOT / "scenario.schema.json").read_text())
        validator = Draft202012Validator(schema)
        fixture = (
            ROOT
            / "scenarios/kit-close"
            / "a-close-after-its-shutdown-was-cut-says-the-shutdown-did-not-finish.json"
        )
        for step, valid in (
            ({"close_cut_at": "closing"}, True),
            ({"close_cut_at": ""}, False),
            ({"close_cut_at": "closing", "as": "x"}, False),
        ):
            with self.subTest(step=step):
                scenario = json.loads(fixture.read_text())
                scenario["steps"][0] = step
                self.assertEqual(validator.is_valid(scenario), valid)
        for owner, valid in (("kit", True), ("integrator", True), ("nobody", False), (True, False)):
            with self.subTest(owner=owner):
                scenario = json.loads(fixture.read_text())
                scenario["setup"]["kit"] = {"store_owner": owner}
                self.assertEqual(validator.is_valid(scenario), valid)
        for closes, valid in (
            (["held"], True),
            ({"$unordered": ["held"]}, True),
            ({"$unordered": "held"}, False),
            ("held", False),
        ):
            with self.subTest(closes=closes):
                scenario = json.loads(fixture.read_text())
                scenario["expect"]["channel_closes"] = closes
                self.assertEqual(validator.is_valid(scenario), valid)

    def test_a_scripted_source_needs_its_feature_and_a_channel(self) -> None:
        schema = json.loads((ROOT / "scenario.schema.json").read_text())
        validator = Draft202012Validator(schema)
        fixture = (
            ROOT
            / "scenarios/kit-close"
            / "every-source-s-task-is-cut-whatever-its-stop-does.json"
        )
        scenario = json.loads(fixture.read_text())
        self.assertTrue(validator.is_valid(scenario))
        for change, valid in (
            (lambda s: s.pop("requires_features"), False),
            (lambda s: s.update(requires_features=["conference"]), False),
            (lambda s: s["setup"]["sources"][0].pop("channel_id"), False),
            (lambda s: s["setup"]["sources"][0].update(restart_delay_ms=0), False),
            (lambda s: s["setup"]["sources"][0].update(health=[]), False),
        ):
            with self.subTest(change=change):
                candidate = json.loads(fixture.read_text())
                change(candidate)
                self.assertEqual(validator.is_valid(candidate), valid)

    def test_a_virtual_clock_needs_no_feature_and_advances_by_ms(self) -> None:
        schema = json.loads((ROOT / "scenario.schema.json").read_text())
        validator = Draft202012Validator(schema)
        fixture = (
            ROOT
            / "scenarios/video"
            / "the-bridge-asks-for-keyframes-again-once-per-keyframe-interval.json"
        )
        self.assertTrue(validator.is_valid(json.loads(fixture.read_text())))
        for change, valid in (
            (lambda s: s.update(requires_features=["realtime"]), True),
            # The core's durations follow it too (a breaker's cooldown, a
            # retry's delay): the clock asks for no feature of its own.
            (lambda s: s.update(requires_features=["recording"]), True),
            (lambda s: s.pop("requires_features"), True),
            (lambda s: s["setup"].update(virtual_clock=False), False),
            (lambda s: s["steps"][3].update(waiters=2), True),
            (lambda s: s["steps"][3].update(waiters=0), False),
            (lambda s: s["steps"][3].update(ms=-1), False),
            (lambda s: s["steps"][3].update(ms=1.5), False),
            (lambda s: s["steps"][3].pop("ms"), False),
        ):
            with self.subTest(change=change):
                candidate = json.loads(fixture.read_text())
                change(candidate)
                self.assertEqual(validator.is_valid(candidate), valid)

    def test_a_registry_session_writes_local_files_inside_its_own_directory(self) -> None:
        schema = json.loads((ROOT / "scenario.schema.json").read_text())
        validator = Draft202012Validator(schema)
        fixture = (
            ROOT
            / "scenarios/local-skills"
            / "a-reference-is-read-where-its-links-lead-and-refused-outside.json"
        )
        self.assertTrue(validator.is_valid(json.loads(fixture.read_text())))

        def files(s: dict) -> dict:
            return s["steps"][0]["files"]

        def operations(s: dict) -> list:
            return s["steps"][0]["operations"]

        for change, valid in (
            (lambda s: files(s).update({"a/b.md": "text"}), True),
            (lambda s: files(s).update({"/etc/x": "text"}), False),
            (lambda s: files(s).update({"a/../b": "text"}), False),
            (lambda s: files(s).update({"./a": "text"}), False),
            (lambda s: files(s).update({"a//b": "text"}), False),
            (lambda s: files(s).update({"a": {"link": ""}}), False),
            (lambda s: files(s).update({"a": {"link": "b", "mode": 1}}), False),
            (lambda s: files(s).update({"a": 1}), False),
            (lambda s: operations(s).append({"method": "discover", "directories": []}), True),
            (lambda s: operations(s).append({"method": "discover", "strict": False}), False),
            (lambda s: operations(s).append(
                {"method": "discover", "directories": ["../x"]}), False),
            (lambda s: operations(s).append(
                {"method": "discover", "directories": ["x"], "strict": "no"}), False),
            (lambda s: operations(s).append({"method": "register", "skill_dir": "a/b"}), True),
            (lambda s: operations(s).append({"method": "register", "skill_dir": "/a"}), False),
            (lambda s: operations(s).append({"method": "register"}), False),
            (lambda s: operations(s).append({"method": "get_metadata", "name": "a"}), True),
            (lambda s: operations(s).append({"method": "get_metadata"}), False),
            (lambda s: operations(s).append(
                {"method": "get_unavailable_reason", "name": "a"}), True),
            (lambda s: operations(s).append({"method": "closed_tool_names"}), True),
            (lambda s: operations(s).append(
                {"method": "closed_tool_names", "activated": ["a"]}), True),
            (lambda s: operations(s).append(
                {"method": "closed_tool_names", "activated": "a"}), False),
        ):
            with self.subTest(change=change):
                candidate = json.loads(fixture.read_text())
                change(candidate)
                self.assertEqual(validator.is_valid(candidate), valid)

    def test_a_delivery_raises_a_named_built_in_error_alone(self) -> None:
        schema = json.loads((ROOT / "scenario.schema.json").read_text())
        validator = Draft202012Validator(schema)
        fixture = (
            ROOT
            / "scenarios/delivery"
            / "a-delivery-error-is-retried-when-the-policy-names-its-type-or-a-type-it-derives-from.json"
        )
        self.assertTrue(validator.is_valid(json.loads(fixture.read_text())))

        def deliver(s: dict) -> dict:
            return s["setup"]["channels"][1]["deliver"][0]

        for change, valid in (
            (lambda s: deliver(s)["raises"].update(kind="OSError"), False),
            (lambda s: deliver(s)["raises"].pop("message"), False),
            (lambda s: deliver(s)["raises"].update(code="E1"), False),
            (lambda s: deliver(s).update(fail="down"), False),
            (lambda s: deliver(s).update(refuse={"error": "down"}), False),
            (lambda s: deliver(s).update(gate="held"), True),
        ):
            with self.subTest(change=change):
                candidate = json.loads(fixture.read_text())
                change(candidate)
                self.assertEqual(validator.is_valid(candidate), valid)

    def test_a_turn_s_cleanup_and_an_action_on_its_own_task_make_actions(self) -> None:
        schema = json.loads((ROOT / "scenario.schema.json").read_text())
        validator = Draft202012Validator(schema)
        fixture = (
            ROOT
            / "scenarios/kit-close"
            / "a-turn-s-cleanup-closing-the-kit-the-close-cut-joins-that-close.json"
        )
        close = {"call": "close", "as": "cleanup"}
        for reaction, valid in (
            ({"gate": "turn", "on_cut": [close]}, True),
            ({"gate": "turn", "on_cut": [{**close, "own_task": True}]}, True),
            ({"gate": "turn", "on_cut": []}, False),
            ({"gate": "turn", "on_cut": [{**close, "own_task": False}]}, False),
        ):
            with self.subTest(reaction=reaction):
                scenario = json.loads(fixture.read_text())
                scenario["setup"]["channels"][1]["on_event"][0] = reaction
                self.assertEqual(validator.is_valid(scenario), valid)

    def test_a_turn_s_end_is_held_at_a_named_gate(self) -> None:
        schema = json.loads((ROOT / "scenario.schema.json").read_text())
        validator = Draft202012Validator(schema)
        fixture = (
            ROOT
            / "scenarios/delivery"
            / "a-cancel-past-its-bound-reports-the-cleanup-incomplete-and-lets-it-run.json"
        )
        for gate, valid in (("end-owed", True), (1, False), (True, False), ({}, False)):
            with self.subTest(gate=gate):
                scenario = json.loads(fixture.read_text())
                scenario["setup"]["channels"][2]["holds_end"] = gate
                self.assertEqual(validator.is_valid(scenario), valid)
        for ends, valid in (({"agent": []}, True), ({"agent": "cut"}, False), ([], False)):
            with self.subTest(ends=ends):
                scenario = json.loads(fixture.read_text())
                scenario["expect"]["turn_ends"] = ends
                self.assertEqual(validator.is_valid(scenario), valid)
        for name, valid in (("cleanup_incomplete", True), ("cleanup_unfinished", False)):
            with self.subTest(name=name):
                scenario = json.loads(fixture.read_text())
                step = next(s for s in scenario["steps"] if s.get("call") == "delivery.cancel")
                step["expect"] = {"error": name}
                self.assertEqual(validator.is_valid(scenario), valid)

    def test_an_owner_is_killed_and_a_turn_holds_its_cpu_apart(self) -> None:
        validator = Draft202012Validator(json.loads((ROOT / "scenario.schema.json").read_text()))
        killed = ROOT / (
            "scenarios/executors/a-turn-whose-owner-was-killed-is-cut-owner-lost-on-its-executor.json"
        )
        for call, valid in (("owner.kill", True), ("owner.stop", False)):
            with self.subTest(call=call):
                scenario = json.loads(killed.read_text())
                step = next(s for s in scenario["steps"] if s.get("call") == "owner.kill")
                step["call"] = call
                self.assertEqual(validator.is_valid(scenario), valid)
        for frames, valid in ((["heartbeat"], True), ([1], False), ("heartbeat", False)):
            with self.subTest(frames=frames):
                scenario = json.loads(killed.read_text())
                scenario["expect"]["killed_owner_frames"] = frames
                self.assertEqual(validator.is_valid(scenario), valid)
        busy = ROOT / (
            "scenarios/executors"
            "/a-turn-busy-with-its-cpu-on-an-executor-in-a-process-of-its-own-still-beats.json"
        )
        for held, valid in ((1500, True), (0, False), ("1500", False)):
            with self.subTest(held=held):
                scenario = json.loads(busy.read_text())
                scenario["setup"]["channels"][1]["on_event"][0]["holds_cpu_ms"] = held
                self.assertEqual(validator.is_valid(scenario), valid)
        for apart, valid in ((True, True), ("yes", False)):
            with self.subTest(apart=apart):
                scenario = json.loads(busy.read_text())
                scenario["setup"]["executors"][0]["own_process"] = apart
                self.assertEqual(validator.is_valid(scenario), valid)

    def test_an_acp_agent_acts_after_its_reply(self) -> None:
        validator = Draft202012Validator(json.loads((ROOT / "scenario.schema.json").read_text()))
        fixture = ROOT / (
            "scenarios/executors/a-hook-on-an-executor-fired-by-an-acp-agent-between-prompts"
            "-reads-the-last-turn-s-context-and-changes-nothing.json"
        )
        for after, valid in (
            ({"gate": "later", "updates": []}, True),
            ({"gate": "later", "prompt": "again"}, False),
            ({"permission_steps": {}}, False),
        ):
            with self.subTest(after=after):
                scenario = json.loads(fixture.read_text())
                scenario["setup"]["channels"][1]["acp"]["agent"]["prompts"][0]["after_reply"] = after
                self.assertEqual(validator.is_valid(scenario), valid)
        for call, valid in (("current_turn_host", True), ("current_turn_hosts", False)):
            with self.subTest(call=call):
                scenario = json.loads(fixture.read_text())
                hook = scenario["setup"]["executors"][0]["hooks"][0]
                hook["reactions"][1]["do"][0]["call"] = call
                self.assertEqual(validator.is_valid(scenario), valid)

    def test_a_round_ends_on_a_stop_reason_of_the_contract_and_never_a_vendor_s(self) -> None:
        validator = Draft202012Validator(json.loads((ROOT / "scenario.schema.json").read_text()))
        fixture = ROOT / "scenarios/tools/a-malformed-call-is-told-and-tried-again-on-the-first-round.json"
        for finish_reason, valid in (
            ("stop", True),
            ("tool_calls", True),
            ("length", True),
            ("content_filter", True),
            ("refusal", True),
            ("malformed_call", True),
            ("unexpected_call", True),
            ("error", True),
            (None, True),
            ("end_turn", False),
            ("MAX_TOKENS", False),
            ("MALFORMED_FUNCTION_CALL", False),
            ("Stop", False),
        ):
            with self.subTest(finish_reason=finish_reason):
                scenario = json.loads(fixture.read_text())
                scenario["setup"]["channels"][1]["model"]["rounds"][0]["finish_reason"] = finish_reason
                self.assertEqual(validator.is_valid(scenario), valid)

    def test_a_chat_dialect_states_the_core_s_options_and_names_no_vendor(self) -> None:
        validator = Draft202012Validator(json.loads((ROOT / "scenario.schema.json").read_text()))
        fixture = ROOT / "scenarios/reasoning/a-named-thinking-field-carries-a-round-s-reasoning.json"
        for dialect, valid in (
            ({}, True),
            ({"thinking_field": "reasoning_content"}, True),
            (
                {
                    "thinking_field": "reasoning",
                    "names_tool_results": True,
                    "flattens_text": True,
                    "round_thinking_required": True,
                    "round_thinking_placeholder": " ",
                },
                True,
            ),
            ("default", False),
            ({"thinking_field": ""}, False),
            ({"thinking_field": None}, False),
            ({"names_tool_results": "yes"}, False),
            ({"round_thinking_placeholder": 1}, False),
            ({"dialect": "default"}, False),
            ({"round_thinking_required": True}, False),
            ({"thinking_field": "reasoning", "round_thinking_required": False}, True),
            ({"thinking_field": "reasoning", "round_thinking_placeholder": " "}, False),
            (
                {
                    "thinking_field": "reasoning",
                    "round_thinking_required": False,
                    "round_thinking_placeholder": " ",
                },
                False,
            ),
            ({"thinking_field": "reasoning", "round_thinking_placeholder": ""}, True),
        ):
            with self.subTest(dialect=dialect):
                scenario = json.loads(fixture.read_text())
                scenario["setup"]["channels"][1]["model"]["chat_dialect"] = dialect
                self.assertEqual(validator.is_valid(scenario), valid)

    def test_a_voice_session_scripts_its_interruption_synthesis_and_outbound_calls(self) -> None:
        validator = Draft202012Validator(json.loads((ROOT / "scenario.schema.json").read_text()))
        fixture = ROOT / "scenarios/voice/a-reply-walks-the-outbound-stages-in-their-order.json"
        for member, value, valid in (
            ("interruption", {"strategy": "confirmed", "min_speech_ms": 1}, True),
            ("interruption", {"strategy": "polite"}, False),
            ("interruption", {"echo_guard_ms": -1}, False),
            ("interruption", {"backchannel_detector": "phrases"}, False),
            ("max_sentences", 2, True),
            ("max_sentences", 0, False),
            ("backchannel_decisions", [{"is_backchannel": False, "pending": True}], True),
            ("backchannel_decisions", [{"pending": True}], False),
            ("backchannel_decisions", [{"transcript": "Ou", "is_backchannel": False, "pending": True}], True),
            ("stt", {"streams": [{"results": [{"text": "Ou", "final": False, "gate": "words"}]}]}, True),
            ("stt", {"streams": [{"results": [{"text": "Ou", "gate": 1}]}]}, False),
            ("tts", {"context_level": "audio", "word_ms": 1, "gates": [None, "g"]}, True),
            ("tts", {"context_level": "prosody"}, False),
            ("tts", {"voices": [{"id": "v", "language": None}], "max_dialogue_speakers": 2}, True),
            ("tts", {"voices": [{"name": "nameless"}]}, False),
            ("tts", {"vendor": "any"}, False),
            ("tts_context", {"include_audio": True, "max_audio_seconds": 0.5}, True),
            ("tts_context", {"max_turns": 0}, False),
            ("playback_gates", [None, "playing"], True),
            ("playback_gates", [], False),
            ("playback_fails", ["alice"], True),
            ("playback_fails", "alice", False),
        ):
            with self.subTest(member=member, value=value):
                scenario = json.loads(fixture.read_text())
                scenario["steps"][0][member] = value
                self.assertEqual(validator.is_valid(scenario), valid)
        scenario = json.loads(fixture.read_text())
        scenario["steps"][0]["playback_gate"] = "playing"
        scenario["steps"][0]["playback_gates"] = ["playing"]
        self.assertFalse(validator.is_valid(scenario))
        for step, valid in (
            ({"call": "voice.send_dtmf", "channel_id": "phone", "participant_id": "alice", "digit": "#"}, True),
            ({"call": "voice.send_dtmf", "channel_id": "phone", "participant_id": "alice", "digit": "1", "duration_ms": 80}, True),
            ({"call": "voice.send_dtmf", "channel_id": "phone", "participant_id": "alice"}, False),
            ({"call": "voice.play", "channel_id": "phone", "participant_id": "alice", "audio": "UklGRg=="}, True),
            ({"call": "voice.play", "channel_id": "phone", "participant_id": "alice"}, False),
            ({"call": "voice.list_voices", "channel_id": "phone", "language": "fr", "query": "warm"}, True),
            ({"call": "voice.list_voices", "language": "fr"}, False),
            (
                {
                    "call": "voice.synthesize_dialogue",
                    "channel_id": "phone",
                    "turns": [{"speaker": "a", "text": "Hi."}],
                    "voices": {"a": "v"},
                },
                True,
            ),
            (
                {
                    "call": "voice.synthesize_dialogue",
                    "channel_id": "phone",
                    "turns": [{"speaker": "a"}],
                    "voices": {"a": "v"},
                },
                False,
            ),
            (
                {
                    "call": "voice.send_dtmf",
                    "channel_id": "phone",
                    "participant_id": "alice",
                    "digit": "1",
                    "expect": {"error": {"name": "session_ended"}},
                },
                True,
            ),
        ):
            with self.subTest(step=step):
                scenario = json.loads(fixture.read_text())
                scenario["steps"].append(step)
                self.assertEqual(validator.is_valid(scenario), valid)
        scenario = json.loads(fixture.read_text())
        scenario["expect"] = {"voice_events": {"r1": [{"event": "tts_error"}]}}
        self.assertTrue(validator.is_valid(scenario))

    def test_a_voice_session_takes_legacy_interruption_redaction_and_transport_traces(self) -> None:
        validator = Draft202012Validator(json.loads((ROOT / "scenario.schema.json").read_text()))
        fixture = ROOT / "scenarios/voice/a-reply-walks-the-outbound-stages-in-their-order.json"
        for members, valid in (
            ({"interruption": None}, True),
            ({"interruption": None, "barge_in_threshold_ms": 0}, True),
            ({"interruption": {}, "barge_in_threshold_ms": 60000}, True),
            ({"barge_in_threshold_ms": -1}, False),
            ({"interruption": None, "backchannel_decisions": [{"is_backchannel": True}]}, False),
            ({"dtmf_redaction": {}}, True),
            ({"dtmf_redaction": True}, False),
            ({"dtmf_redaction": {"keep_first": 4}}, False),
            ({"tts": {"supports_streaming_input": False}}, True),
            ({"tts": {"supports_streaming_input": "no"}}, False),
        ):
            with self.subTest(members=members):
                scenario = json.loads(fixture.read_text())
                scenario["steps"][0].update(members)
                self.assertEqual(validator.is_valid(scenario), valid)
        trace = {"direction": "inbound", "protocol": "scripted", "summary": "Offer"}
        for step, valid in (
            ({"call": "voice.trace", "channel_id": "phone", "participant_id": "alice", "trace": trace}, True),
            (
                {
                    "call": "voice.trace",
                    "channel_id": "phone",
                    "participant_id": "alice",
                    "trace": {**trace, "raw": {"base64": "AQI="}, "metadata": {"k": 1}, "room_id": None},
                },
                True,
            ),
            ({"call": "voice.trace", "channel_id": "phone", "trace": trace}, False),
            (
                {
                    "call": "voice.trace",
                    "channel_id": "phone",
                    "participant_id": "alice",
                    "trace": {**trace, "session_id": "s"},
                },
                False,
            ),
            ({"call": "realtime.trace", "channel_id": "rt", "session_id": "s1", "trace": trace}, True),
            ({"call": "realtime.trace", "channel_id": "rt", "trace": {"summary": "Offer"}}, False),
        ):
            with self.subTest(step=step):
                scenario = json.loads(fixture.read_text())
                scenario["steps"].append(step)
                self.assertEqual(validator.is_valid(scenario), valid)

    def test_a_voice_pipeline_states_its_stages_transport_and_sessions(self) -> None:
        schema = json.loads((ROOT / "scenario.schema.json").read_text())
        validator = Draft202012Validator(schema)
        fixture = ROOT / "scenarios/voice/a-reply-walks-the-outbound-stages-in-their-order.json"
        self.assertTrue(validator.is_valid(json.loads(fixture.read_text())))
        for member, value, valid in (
            ("capabilities", ["native_aec", "dtmf_signaling"], True),
            ("capabilities", ["echo_cancelling"], False),
            ("session_ids", {"alice": ""}, False),
            ("aec", {"output": 5}, False),
            ("agc", {"gain": 2}, False),
            ("postprocessors", [{"output": "AQI="}], False),
            ("recorder", {"mode": "inbound_only"}, True),
            ("recorder", {"mode": "stereo"}, False),
            ("recorder", {"trigger": "always"}, False),
            ("vad_config", {"silence_threshold_ms": 300}, True),
            ("vad_config", {"threshold": 0.5}, False),
            ("contract", {"internal_format": {"sample_rate": 8000}}, True),
            ("contract", {"internal_format": {"codec": "opus"}}, False),
            ("reference_continues", True, False),
        ):
            with self.subTest(member=member, value=value):
                scenario = json.loads(fixture.read_text())
                scenario["steps"][0][member] = value
                self.assertEqual(validator.is_valid(scenario), valid)
        for step, valid in (
            ({"call": "voice.join", "channel_id": "phone", "participant_id": "alice"}, True),
            ({"call": "voice.join", "channel_id": "phone", "session_id": "s"}, False),
            ({"call": "voice.leave", "channel_id": "phone", "participant_id": "alice"}, True),
            (
                {
                    "call": "voice.dtmf_received",
                    "channel_id": "phone",
                    "participant_id": "alice",
                    "digit": "#",
                    "duration_ms": 120,
                },
                True,
            ),
            (
                {
                    "call": "voice.dtmf_received",
                    "channel_id": "phone",
                    "participant_id": "alice",
                    "duration_ms": 120,
                },
                False,
            ),
            (
                {
                    "call": "voice.feed",
                    "channel_id": "phone",
                    "participant_id": "alice",
                    "frames": ["AQI="],
                    "sample_rate": 8000,
                    "channels": 2,
                    "timestamp_ms": 40,
                },
                True,
            ),
            (
                {
                    "call": "voice.feed",
                    "channel_id": "phone",
                    "participant_id": "alice",
                    "frames": ["AQI="],
                    "sample_rate": "8k",
                },
                False,
            ),
            ({"call": "voice.read", "channel_id": "phone", "stages": "aec"}, False),
            ({"call": "voice.read", "channel_id": "phone", "calls": ["process"]}, True),
        ):
            with self.subTest(step=step):
                scenario = json.loads(fixture.read_text())
                scenario["steps"].append(step)
                self.assertEqual(validator.is_valid(scenario), valid)

    def test_a_realtime_channel_states_its_tools_policy_and_backend(self) -> None:
        schema = json.loads((ROOT / "scenario.schema.json").read_text())
        validator = Draft202012Validator(schema)
        fixture = ROOT / "scenarios/realtime/a-backend-reads-each-call-s-outcome.json"
        self.assertTrue(validator.is_valid(json.loads(fixture.read_text())))
        agent = {"id": "a", "type": "ai", "model": {"rounds": [{"text": "x"}]}}
        for member, value, valid in (
            ("tool_policy", {"deny": ["secret"]}, True),
            ("tool_policy", {"block": ["secret"]}, False),
            ("tool_result_max_length", 100, True),
            ("tool_result_max_length", 0, False),
            ("tool_handler", False, True),
            ("tool_handler", True, False),
            ("reasoning", {"agent": agent}, True),
            ("reasoning", {"agent_of": "helper"}, False),
            ("reasoning", {"runs": [[{"call": "lookup", "via": "execute"}]]}, False),
            ("reasoning", {"runs": [[{"say": "x", "loud": True}]]}, False),
            ("reasoning", {"runs": [[{"delegate": {"agent_id": "w"}}]]}, False),
            ("reasoning", {"agent": agent, "runs": [[]]}, False),
            ("reasoning_timeout_ms", 0, False),
        ):
            with self.subTest(member=member, value=value):
                scenario = json.loads(fixture.read_text())
                scenario["setup"]["channels"][0]["realtime"][member] = value
                self.assertEqual(validator.is_valid(scenario), valid)
        for tool, valid in (
            ({"fails": "down"}, True),
            ({"action": "end_session", "in_task": "awaited", "after_gate": "g", "result": "x"}, True),
            ({"action": "detach", "result": "x"}, False),
            ({"in_task": "unawaited", "result": "x"}, False),
            ({"gate": "g"}, False),
            ({"parameters": {"type": "object"}, "result": "x"}, True),
            ({"action": "end_session", "delay_ms": 300, "result": "x"}, True),
            ({"delay_ms": 0, "result": "x"}, False),
        ):
            with self.subTest(tool=tool):
                scenario = json.loads(fixture.read_text())
                scenario["setup"]["channels"][0]["realtime"]["tools"]["broken"] = tool
                self.assertEqual(validator.is_valid(scenario), valid)
        call = {"call": "realtime.tool_call", "channel_id": "rt", "call_id": "c", "name": "n"}
        for step, valid in (
            ({**call, "arguments_text": "[1]"}, True),
            ({**call, "arguments_text": "[1]", "arguments": {}}, False),
            ({**call, "arguments_text": {}}, False),
            ({"call": "realtime.configure", "channel_id": "rt", "tools": ["lookup"]}, True),
            ({"call": "realtime.configure", "channel_id": "rt"}, False),
            (
                {
                    "call": "realtime.start",
                    "channel_id": "rt",
                    "room_id": "r1",
                    "participant_id": "p",
                    "tools": ["lookup"],
                },
                True,
            ),
            ({"call": "telemetry.spans", "site": "owner", "kind": "realtime.session"}, True),
        ):
            with self.subTest(step=step):
                scenario = json.loads(fixture.read_text())
                scenario["steps"].append(step)
                self.assertEqual(validator.is_valid(scenario), valid)

    def test_a_realtime_channel_and_a_conference_state_their_servers_bounds_and_scripts(
        self,
    ) -> None:
        schema = json.loads((ROOT / "scenario.schema.json").read_text())
        validator = Draft202012Validator(schema)
        fixture = ROOT / "scenarios/realtime/a-backend-reads-each-call-s-outcome.json"
        server = {"label": "crm", "tools": [{"name": "t", "returns": "x"}]}
        for member, value, valid in (
            ("mcp_servers", [server], True),
            ("mcp_servers", [], False),
            ("native_tools", [{"type": "builtin_search"}], True),
            ("native_tools", [{"name": "named"}], False),
            ("native_tools", [{}], False),
            ("tool_timeout_ms", None, True),
            ("tool_timeout_ms", 0, False),
            ("tool_timeouts_ms", {"t": 50}, True),
            ("tool_timeouts_ms", {"t": "50"}, False),
            ("skill_delivery_mode", "inline_full", True),
            ("skill_delivery_mode", "eager", False),
            ("supports_context_preservation", True, True),
            ("supports_context_preservation", "yes", False),
        ):
            with self.subTest(member=member, value=value):
                scenario = json.loads(fixture.read_text())
                scenario["setup"]["channels"][0]["realtime"][member] = value
                self.assertEqual(validator.is_valid(scenario), valid)
        for tool, valid in (
            ({"returns_context": True}, True),
            ({"returns_context": False}, False),
            ({"declines": True, "gate": "g"}, True),
            ({"delegate": {"agent_id": "w", "task": "t", "notify": "rt"}, "result": "x"}, True),
            ({"delegate": {"agent_id": "w"}, "result": "x"}, False),
            ({"delegate": {"agent_id": "w", "task": "t"}}, False),
        ):
            with self.subTest(tool=tool):
                scenario = json.loads(fixture.read_text())
                scenario["setup"]["channels"][0]["realtime"]["tools"]["scripted"] = tool
                self.assertEqual(validator.is_valid(scenario), valid)
        for kind, valid in (("realtime_audio_video", True), ("voice", False)):
            with self.subTest(kind=kind):
                scenario = json.loads(fixture.read_text())
                scenario["setup"]["channels"][0]["type"] = kind
                self.assertEqual(validator.is_valid(scenario), valid)
        opened = {"call": "conference.open", "channel_id": "c", "room_id": "r1"}
        for step, valid in (
            ({**opened, "tools": {"t": {"declines": True}}}, True),
            ({**opened, "tools": {"t": {"delegate": {"agent_id": "w", "task": "t"}}}}, False),
            ({**opened, "tools": {}, "system_prompt": "p", "mcp_servers": [server]}, True),
            ({**opened, "system_prompt": 1}, False),
            ({"call": "setup_realtime_delegation", "channel_id": "rt", "handler": "h"}, True),
            ({"call": "setup_realtime_delegation", "agent_id": "a", "handler": "h"}, False),
        ):
            with self.subTest(step=step):
                scenario = json.loads(fixture.read_text())
                scenario["steps"].append(step)
                self.assertEqual(validator.is_valid(scenario), valid)

    def test_a_realtime_session_states_its_traits_audio_and_answers(self) -> None:
        schema = json.loads((ROOT / "scenario.schema.json").read_text())
        validator = Draft202012Validator(schema)
        fixture = ROOT / "scenarios/realtime/a-full-duplex-session-fires-no-barge-in.json"
        self.assertTrue(validator.is_valid(json.loads(fixture.read_text())))
        for member, value, valid in (
            ("full_duplex", True, True),
            ("full_duplex", "yes", False),
            ("supports_tools", False, True),
            ("supports_mid_session_reconfigure", False, True),
            ("inject_result", None, True),
            ("inject_result", {"status": "not_sent", "reason": "busy", "retryable": True}, True),
            ("inject_result", {"status": "queued"}, False),
            ("inject_result", {"reason": "busy"}, False),
            ("submit_gate", "sending", True),
            ("submit_error", 5, False),
            ("mute_on_tool_call", True, True),
            ("pipeline", {"vad": [{"type": "speech_start"}], "denoiser": {"output": "AQI="}}, True),
            ("pipeline", {"recorder": {}}, True),
            ("pipeline", {"postprocessors": []}, False),
            ("pipeline", {"aec": {"gain": 2}}, False),
            ("server_vad", False, False),
        ):
            with self.subTest(member=member, value=value):
                scenario = json.loads(fixture.read_text())
                scenario["setup"]["channels"][0]["realtime"][member] = value
                if member == "pipeline":
                    self.assertFalse(validator.is_valid(scenario))
                    scenario["requires_features"].append("realtime_pipeline")
                self.assertEqual(validator.is_valid(scenario), valid)
        for step, valid in (
            ({"call": "realtime.start", "channel_id": "turns", "room_id": "r1",
              "participant_id": "alice", "gate": "connecting", "fail": "refused"}, True),
            ({"call": "realtime.start", "channel_id": "turns", "room_id": "r1",
              "participant_id": "alice", "gate": 1}, False),
            ({"call": "realtime.transcribe", "channel_id": "turns", "text": "Hi",
              "role": "assistant", "is_final": False}, True),
            ({"call": "realtime.transcribe", "channel_id": "turns", "text": "Hi",
              "role": "system"}, False),
            ({"call": "realtime.speech", "channel_id": "turns", "edge": "start"}, True),
            ({"call": "realtime.speech", "channel_id": "turns", "edge": "middle"}, False),
            ({"call": "realtime.audio", "channel_id": "turns", "source": "transport",
              "frames": ["AQI="]}, True),
            ({"call": "realtime.audio", "channel_id": "turns", "source": "client",
              "frames": ["AQI="]}, False),
            ({"call": "realtime.audio", "channel_id": "turns", "source": "provider",
              "frames": []}, False),
            ({"call": "realtime.audio", "channel_id": "turns", "source": "transport",
              "frames": ["AQI="], "room_id": "r2"}, True),
            ({"call": "realtime.audio", "channel_id": "turns", "source": "transport",
              "frames": ["AQI="], "room_id": 2}, False),
            ({"call": "realtime.response", "channel_id": "turns", "edge": "end"}, True),
            ({"call": "realtime.response", "channel_id": "turns"}, False),
            ({"call": "realtime.wait_idle", "channel_id": "turns", "room_id": "r1",
              "timeout_ms": 100}, True),
            ({"call": "realtime.wait_idle", "channel_id": "turns", "room_id": "r1",
              "timeout_ms": 0}, False),
            ({"call": "realtime.read", "channel_id": "turns", "stages": ["recorder"],
              "calls": ["tap_outbound"]}, True),
            ({"call": "realtime.read", "channel_id": "turns", "stages": "recorder"}, False),
            ({"call": "realtime.start", "channel_id": "turns", "room_id": "r1",
              "participant_id": "alice", "expect": {"error": "provider_failed"}}, True),
        ):
            with self.subTest(step=step):
                scenario = json.loads(fixture.read_text())
                scenario["steps"].append(step)
                self.assertEqual(validator.is_valid(scenario), valid)

    def test_a_realtime_session_states_its_configuration_and_usage(self) -> None:
        schema = json.loads((ROOT / "scenario.schema.json").read_text())
        validator = Draft202012Validator(schema)
        fixture = ROOT / "scenarios/realtime/reconfiguring-a-session-changes-that-session-only.json"
        self.assertTrue(validator.is_valid(json.loads(fixture.read_text())))
        for member, value, valid in (
            ("system_prompt", "Be brief", True),
            ("system_prompt", None, False),
            ("voice", "calm", True),
            ("on_usage", {}, True),
            ("on_usage", {"gate": "billing", "fails": "down"}, True),
            ("on_usage", {"gate": 1}, False),
            ("on_usage", {"blocks": True}, False),
        ):
            with self.subTest(member=member, value=value):
                scenario = json.loads(fixture.read_text())
                scenario["setup"]["channels"][0]["realtime"][member] = value
                self.assertEqual(validator.is_valid(scenario), valid)
        start = {"call": "realtime.start", "channel_id": "rt", "room_id": "r1", "participant_id": "p"}
        usage = {"call": "realtime.usage", "channel_id": "rt", "input_tokens": 3, "output_tokens": 4}
        for step, valid in (
            ({**start, "system_prompt": "Own", "voice": "own"}, True),
            ({**start, "voice": 3}, False),
            ({"call": "realtime.reconfigure", "channel_id": "rt"}, True),
            (
                {
                    "call": "realtime.reconfigure",
                    "channel_id": "rt",
                    "room_id": "r2",
                    "system_prompt": "Handoff",
                    "voice": "other",
                    "tools": ["lookup"],
                },
                True,
            ),
            ({"call": "realtime.reconfigure", "channel_id": "rt", "tools": "lookup"}, False),
            (
                {"call": "realtime.configure", "channel_id": "rt", "tools": [], "voice": "v"},
                True,
            ),
            ({"call": "realtime.configure", "channel_id": "rt", "system_prompt": "x"}, False),
            (usage, True),
            ({**usage, "details": {"cached_tokens": 2}}, True),
            ({**usage, "input_tokens": -1}, False),
            ({"call": "realtime.usage", "channel_id": "rt", "input_tokens": 3}, False),
        ):
            with self.subTest(step=step):
                scenario = json.loads(fixture.read_text())
                scenario["steps"].append(step)
                self.assertEqual(validator.is_valid(scenario), valid)

    def test_a_capture_source_and_a_realtime_session_s_state(self) -> None:
        schema = json.loads((ROOT / "scenario.schema.json").read_text())
        validator = Draft202012Validator(schema)
        fixture = (
            ROOT
            / "scenarios/realtime/an-utterance-replayed-from-its-mark-reaches-the-provider-ahead-of-the-live-audio.json"
        )
        self.assertTrue(validator.is_valid(json.loads(fixture.read_text())))
        for member, value, valid in (
            ("capture_source", "mic", True),
            ("capture_source", 1, False),
            ("reconnects_on_reconfigure", True, True),
            ("reconnects_on_reconfigure", "yes", False),
        ):
            with self.subTest(member=member, value=value):
                scenario = json.loads(fixture.read_text())
                scenario["setup"]["channels"][0]["realtime"][member] = value
                self.assertEqual(validator.is_valid(scenario), valid)
        for sources, valid in (
            ([{"id": "mic"}, {"id": "desk"}], True),
            ([], False),
            ([{}], False),
            ([{"id": "mic", "backlog_seconds": 2}], True),
            ([{"id": "mic", "backlog_seconds": 0}], False),
            ([{"id": "mic", "sample_rate": 8000, "channels": 2}], True),
            ([{"id": "mic", "sample_rate": 0}], False),
            ([{"id": "mic", "max_backlog_bytes": 8, "block_duration_ms": 10}], True),
            ([{"id": "mic", "max_backlog_bytes": 0}], False),
            ([{"id": "mic", "backlog": 2}], False),
        ):
            with self.subTest(sources=sources):
                scenario = json.loads(fixture.read_text())
                scenario["setup"]["capture_sources"] = sources
                self.assertEqual(validator.is_valid(scenario), valid)
        start = {"call": "realtime.start", "channel_id": "rt", "room_id": "r1", "participant_id": "p"}
        for step, valid in (
            ({"call": "capture.mark", "source_id": "mic", "mark": "wake"}, True),
            ({"call": "capture.mark", "source_id": "mic"}, False),
            ({"call": "capture.mark", "source_id": "mic", "mark": ""}, False),
            ({"call": "capture.feed", "source_id": "mic", "frames": ["AQI="]}, True),
            ({"call": "capture.feed", "source_id": "mic", "frames": []}, False),
            ({"call": "capture.feed", "frames": ["AQI="]}, False),
            ({"call": "capture.subscribe", "source_id": "mic", "subscriber": "s"}, True),
            (
                {"call": "capture.subscribe", "source_id": "mic", "subscriber": "s",
                 "since": "wake", "raises": True, "captures_during_replay": ["AQI="]},
                True,
            ),
            ({"call": "capture.subscribe", "source_id": "mic"}, False),
            ({"call": "capture.subscribe", "source_id": "mic", "subscriber": ""}, False),
            (
                {"call": "capture.subscribe", "source_id": "mic", "subscriber": "s",
                 "raises": "yes"},
                False,
            ),
            (
                {"call": "capture.subscribe", "source_id": "mic", "subscriber": "s",
                 "captures_during_replay": []},
                False,
            ),
            ({"call": "capture.unsubscribe", "subscriber": "s"}, True),
            ({"call": "capture.unsubscribe"}, False),
            ({"call": "capture.start", "source_id": "mic"}, True),
            ({"call": "capture.stop", "source_id": "mic"}, True),
            ({"call": "capture.read", "source_id": "mic"}, True),
            ({"call": "capture.read"}, False),
            ({"call": "capture.stop", "source_id": 1}, False),
            ({**start, "capture_since": "wake"}, True),
            ({**start, "capture_since": 1}, False),
            ({"call": "realtime.set_state", "channel_id": "rt", "state": "paused"}, True),
            ({"call": "realtime.set_state", "channel_id": "rt", "state": "held"}, False),
            ({"call": "realtime.set_state", "channel_id": "rt"}, False),
            (
                {"call": "voice.set_state", "channel_id": "phone", "participant_id": "a",
                 "state": "active"},
                True,
            ),
            ({"call": "voice.set_state", "channel_id": "phone", "state": "active"}, False),
            ({"call": "realtime.reconfigure", "channel_id": "rt", "gate": "reconnecting"}, True),
            ({"call": "realtime.reconfigure", "channel_id": "rt", "gate": 1}, False),
        ):
            with self.subTest(step=step):
                scenario = json.loads(fixture.read_text())
                scenario["steps"].append(step)
                self.assertEqual(validator.is_valid(scenario), valid)
        for features, valid in (
            (["realtime", "capture_source"], True),
            (["realtime", "capture_sources"], False),
            (["realtime"], False),
            (["capture_source"], False),
        ):
            with self.subTest(features=features):
                scenario = json.loads(fixture.read_text())
                scenario["requires_features"] = features
                self.assertEqual(validator.is_valid(scenario), valid)

    def test_a_conference_bot_is_read_plugged_granted_and_reported(self) -> None:
        schema = json.loads((ROOT / "scenario.schema.json").read_text())
        validator = Draft202012Validator(schema)
        fixture = ROOT / "scenarios/conference/each-kind-is-plugged-and-unplugged-on-a-running-channel.json"
        self.assertTrue(validator.is_valid(json.loads(fixture.read_text())))
        for step, valid in (
            ({"call": "conference.read", "channel_id": "conf"}, True),
            ({"call": "conference.read", "channel_id": "conf", "calls": ["leave"]}, True),
            ({"call": "conference.read", "channel_id": "conf", "calls": "leave"}, False),
            ({"call": "conference.read", "channel_id": "conf", "calls": ["leave", "leave"]}, False),
            ({"call": "conference.read", "channel_id": "conf", "calls": ["leaves"]}, False),
            ({"call": "conference.ensure_bot", "channel_id": "conf", "room_id": "r1"}, True),
            ({"call": "conference.ensure_bot", "channel_id": "conf"}, False),
            ({"call": "conference.plug", "channel_id": "conf", "kind": "stt"}, True),
            ({"call": "conference.plug", "channel_id": "conf", "kind": "vision"}, True),
            ({"call": "conference.plug", "channel_id": "conf", "kind": "unknown"}, False),
            ({"call": "conference.plug", "channel_id": "conf", "kind": "tts", "tts": {}}, True),
            (
                {"call": "conference.plug", "channel_id": "conf", "kind": "tts",
                 "tts": {"gates": [None, "g"]}},
                True,
            ),
            ({"call": "conference.plug", "channel_id": "conf", "kind": "tts", "tts": None}, False),
            ({"call": "conference.plug", "channel_id": "conf", "kind": "stt", "tts": {}}, False),
            (
                {"call": "conference.plug", "channel_id": "conf", "kind": "recording",
                 "recorder": "rec"},
                True,
            ),
            (
                {"call": "conference.plug", "channel_id": "conf", "kind": "recording",
                 "recorder": None},
                True,
            ),
            ({"call": "conference.plug", "channel_id": "conf", "kind": "recording"}, False),
            (
                {"call": "conference.plug", "channel_id": "conf", "kind": "stt", "recorder": "r"},
                False,
            ),
            ({"call": "conference.unplug", "channel_id": "conf", "kind": "realtime"}, True),
            ({"call": "conference.unplug", "channel_id": "conf", "kind": "vision"}, True),
            ({"call": "conference.unplug", "channel_id": "conf", "kind": "unknown"}, False),
            ({"call": "conference.unplug", "channel_id": "conf"}, False),
            (
                {"call": "conference.set_bot_grants", "channel_id": "conf",
                 "grants": {"subscribe": False, "hidden": True}},
                True,
            ),
            ({"call": "conference.set_bot_grants", "channel_id": "conf", "grants": None}, True),
            (
                {"call": "conference.set_bot_grants", "channel_id": "conf",
                 "grants": {"vision": True}},
                False,
            ),
            ({"call": "conference.set_bot_grants", "channel_id": "conf"}, False),
            ({"call": "conference.bot_lost", "channel_id": "conf", "room_id": "r1"}, True),
            (
                {"call": "conference.bot_lost", "channel_id": "conf", "room_id": "r1",
                 "reason": "gone"},
                True,
            ),
            ({"call": "conference.bot_lost", "channel_id": "conf"}, False),
            (
                {"call": "conference.echo", "channel_id": "conf", "room_id": "r1",
                 "track_id": "b1"},
                True,
            ),
            ({"call": "conference.echo", "channel_id": "conf", "room_id": "r1"}, False),
        ):
            with self.subTest(step=step):
                scenario = json.loads(fixture.read_text())
                scenario["steps"].append(step)
                self.assertEqual(validator.is_valid(scenario), valid)

    def test_a_conference_model_is_scripted_settled_and_plugged(self) -> None:
        schema = json.loads((ROOT / "scenario.schema.json").read_text())
        validator = Draft202012Validator(schema)
        fixture = (
            ROOT
            / "scenarios/conference/the-model-hears-each-window-of-its-tracks-mixed-with-headroom.json"
        )
        self.assertTrue(validator.is_valid(json.loads(fixture.read_text())))
        for member, value, valid in (
            ("realtime", {"full_duplex": True, "input_sample_rate": 24000}, True),
            ("realtime", {"connects": [{"gate": "c"}, {"fail": "down", "error_type": "Down"}]}, True),
            ("realtime", {"connects": [{"fail": "down"}]}, False),
            ("realtime", {"connects": [{"error_type": "Down"}]}, False),
            ("realtime", {"input_sample_rate": 0}, False),
            ("realtime", {"voice": "alloy"}, False),
            ("default_grants", {"publish_audio": False, "moderate": True}, True),
            ("default_grants", {"vision": True}, False),
            ("tool_policy", {"deny": ["x"], "role_overrides": {"owner": {"allow": ["x"],
                                                                          "mode": "replace"}}}, True),
            ("tool_policy", {"role_overrides": {"owner": {"mode": "merge"}}}, False),
        ):
            with self.subTest(member=member, value=value):
                scenario = json.loads(fixture.read_text())
                scenario["steps"][0][member] = value
                self.assertEqual(validator.is_valid(scenario), valid)
        for step, valid in (
            ({"call": "conference.feed", "channel_id": "conf", "track_id": "mic-a",
              "frames": [], "pause_ms": 200}, True),
            ({"call": "conference.feed", "channel_id": "conf", "track_id": "mic-a",
              "frames": [], "pause_ms": 0}, False),
            ({"call": "conference.settle", "channel_id": "conf", "mix": True}, True),
            ({"call": "conference.settle", "channel_id": "conf", "mix": "yes"}, False),
            ({"call": "conference.plug", "channel_id": "conf", "kind": "realtime",
              "realtime": {"connects": [{"fail": "down", "error_type": "Down"}]}}, True),
            ({"call": "conference.plug", "channel_id": "conf", "kind": "stt",
              "realtime": {}}, False),
        ):
            with self.subTest(step=step):
                scenario = json.loads(fixture.read_text())
                scenario["steps"].append(step)
                self.assertEqual(validator.is_valid(scenario), valid)

    def test_a_voice_bridge_states_its_configuration_and_transports(self) -> None:
        schema = json.loads((ROOT / "scenario.schema.json").read_text())
        validator = Draft202012Validator(schema)
        fixture = ROOT / "scenarios/voice/each-session-is-served-by-its-own-transport.json"
        self.assertTrue(validator.is_valid(json.loads(fixture.read_text())))
        for member, value, valid in (
            ("bridge", True, True),
            ("bridge", {"mixing_strategy": "mix", "max_participants": 3}, True),
            ("bridge", {"enabled": False}, True),
            ("bridge", {"mixing_strategy": "sum"}, False),
            ("bridge", {"max_participants": 0}, False),
            ("bridge", {"mixer": "numpy"}, False),
            ("tts", None, True),
            ("tts", False, False),
            ("sample_rates", {"bob": {"input_sample_rate": 8000}}, True),
            ("sample_rates", {"bob": {"rate": 8000}}, False),
            ("sample_rates", {"bob": {"output_sample_rate": 0}}, False),
        ):
            with self.subTest(member=member, value=value):
                scenario = json.loads(fixture.read_text())
                scenario["steps"][0][member] = value
                self.assertEqual(validator.is_valid(scenario), valid)
        for step, valid in (
            ({"call": "voice.add_backend", "channel_id": "phone", "backend": "line"}, True),
            (
                {
                    "call": "voice.add_backend",
                    "channel_id": "phone",
                    "backend": "line",
                    "capabilities": ["native_aec"],
                    "sample_rates": {"caller": {"input_sample_rate": 8000}},
                },
                True,
            ),
            ({"call": "voice.add_backend", "channel_id": "phone", "backend": "primary"}, False),
            ({"call": "voice.add_backend", "channel_id": "phone"}, False),
            ({"call": "voice.connect", "channel_id": "phone", "participant_id": "caller"}, True),
            ({"call": "voice.connect", "channel_id": "phone", "backend": "line"}, False),
            (
                {"call": "voice.client_disconnected", "channel_id": "phone", "participant_id": "c"},
                True,
            ),
            ({"call": "voice.client_disconnected", "channel_id": "phone"}, False),
            (
                {
                    "call": "voice.join",
                    "channel_id": "phone",
                    "participant_id": "carol",
                    "room_id": "r2",
                    "backend": "line",
                    "push": True,
                },
                True,
            ),
            (
                {"call": "voice.join", "channel_id": "phone", "participant_id": "c", "push": 1},
                False,
            ),
        ):
            with self.subTest(step=step):
                scenario = json.loads(fixture.read_text())
                scenario["steps"].append(step)
                self.assertEqual(validator.is_valid(scenario), valid)

    def test_a_conference_states_its_media_arrivals_and_recordings(self) -> None:
        schema = json.loads((ROOT / "scenario.schema.json").read_text())
        validator = Draft202012Validator(schema)
        fixture = (
            ROOT
            / "scenarios/conference/a-lane-s-utterance-is-one-room-event-attributed-to-its-publisher.json"
        )
        self.assertTrue(validator.is_valid(json.loads(fixture.read_text())))
        for member, value, valid in (
            ("vad", [None, {"type": "speech_end"}], True),
            ("vad", [{"type": "loud"}], False),
            ("stt", None, True),
            ("stt", {"streams": [{"results": [{"text": "Hi"}], "gate": "held"}]}, True),
            ("stt", "Hi", False),
            ("agc", {"output": "AQI="}, True),
            ("denoiser", {"gain": 2}, False),
            ("recording", {}, True),
            ("recording", {"format": "flac", "encryption": "vault", "write_gates": {"mic": "w"}}, True),
            ("recording", {"write_gates": {"mic": 1}}, False),
            ("recording", {"recorder": "named"}, False),
            ("max_queued_frames", 2, True),
            ("max_queued_frames", 0, False),
            ("address_keys", ["caller_number"], True),
            ("address_keys", "caller_number", False),
        ):
            with self.subTest(member=member, value=value):
                scenario = json.loads(fixture.read_text())
                scenario["steps"][0][member] = value
                self.assertEqual(validator.is_valid(scenario), valid)
        for step, valid in (
            ({"call": "conference.join", "channel_id": "conf", "participant_id": "d1",
              "display_name": "Dial-in", "metadata": {"phone_number": "+15550101"},
              "client_metadata": {}, "asserts_provenance": False}, True),
            ({"call": "conference.join", "channel_id": "conf", "participant_id": "d1",
              "asserts_provenance": "no"}, False),
            ({"call": "conference.join", "channel_id": "conf", "participant_id": "d1",
              "metadata": ["caller_number"]}, False),
            ({"call": "conference.join", "channel_id": "conf", "participant_id": "d1",
              "client_metadata": "caller"}, False),
            ({"call": "conference.feed", "channel_id": "conf", "track_id": "mic",
              "frames": ["AQA="], "sample_rate": 48000, "channels": 2, "repeat": 3}, True),
            ({"call": "conference.feed", "channel_id": "conf", "track_id": "mic"}, False),
            ({"call": "conference.feed", "channel_id": "conf", "track_id": "mic",
              "frames": ["AQA="], "sample_rate": 0}, False),
            ({"call": "conference.settle", "channel_id": "conf", "track_ids": ["mic"]}, True),
            ({"call": "conference.settle", "channel_id": "conf", "track_ids": []}, False),
            ({"call": "conference.read", "channel_id": "conf"}, True),
            ({"call": "conference.read"}, False),
            ({"call": "recording.read", "channel_id": "conf"}, True),
            ({"call": "recording.read", "recorder": "named"}, True),
            ({"call": "recording.read", "recorder": "named", "channel_id": "conf"}, False),
            ({"call": "recording.read", "channel_id": ""}, False),
            ({"call": "recording.read"}, False),
        ):
            with self.subTest(step=step):
                scenario = json.loads(fixture.read_text())
                scenario["steps"].append(step)
                self.assertEqual(validator.is_valid(scenario), valid)

    def test_a_room_records_with_its_recorders_and_reads_their_calls(self) -> None:
        schema = json.loads((ROOT / "scenario.schema.json").read_text())
        validator = Draft202012Validator(schema)
        fixture = (
            ROOT / "scenarios/recording/recorders-started-on-an-existing-room-start-all-or-nothing.json"
        )
        self.assertTrue(validator.is_valid(json.loads(fixture.read_text())))
        created = {"call": "create_room", "room": {"id": "r2"}}
        for step, valid in (
            ({**created, "recorders": ["a", {"name": "b", "refuses": "no storage"}]}, True),
            ({**created, "recorders": []}, False),
            ({**created, "recorders": [{"refuses": "no storage"}]}, False),
            ({**created, "recorders": [{"name": "b", "fails": "no storage"}]}, False),
            ({"call": "recording.start", "room_id": "r1", "recorder": "a"}, True),
            ({"call": "recording.start", "room_id": "r1", "recorders": ["a", "b"]}, True),
            ({"call": "recording.start", "room_id": "r1", "recorder": "a", "recorders": ["b"]}, False),
            ({"call": "recording.start", "room_id": "r1"}, False),
            ({"call": "recording.list", "room_id": "r1"}, True),
            ({"call": "recording.list"}, False),
            ({"call": "recording.calls", "recorder": "a"}, True),
            ({"call": "recording.calls", "channel_id": "conf", "calls": ["close"]}, True),
            ({"call": "recording.calls", "recorder": "a", "channel_id": "conf"}, False),
            ({"call": "recording.calls", "recorder": "a", "calls": ["on_frame"]}, False),
            ({"call": "recording.calls", "recorder": "a", "calls": []}, False),
        ):
            with self.subTest(step=step):
                scenario = json.loads(fixture.read_text())
                scenario["steps"].append(step)
                self.assertEqual(validator.is_valid(scenario), valid)
        conference = (
            ROOT
            / "scenarios/conference/a-lane-s-utterance-is-one-room-event-attributed-to-its-publisher.json"
        )
        for gates, valid in (
            ({"on_recording_stop": "stopping", "close": "releasing"}, True),
            ({"on_track_removed": "flushing"}, True),
            ({"on_data": "writing"}, False),
            ({"close": 1}, False),
        ):
            with self.subTest(call_gates=gates):
                scenario = json.loads(conference.read_text())
                scenario["steps"][0]["recording"] = {"call_gates": gates}
                self.assertEqual(validator.is_valid(scenario), valid)

    def test_a_conference_opens_with_its_options_and_cancels_calls(self) -> None:
        schema = json.loads((ROOT / "scenario.schema.json").read_text())
        validator = Draft202012Validator(schema)
        fixture = (
            ROOT / "scenarios/conference/an-abandoned-conference-call-interrupts-its-handler-and-sends-nothing.json"
        )
        self.assertTrue(validator.is_valid(json.loads(fixture.read_text())))
        opened = {"call": "conference.open", "channel_id": "conf", "room_id": "r1"}
        for step, valid in (
            ({**opened, "tts": {"gates": ["held"]}, "speak_text_events": False}, True),
            ({**opened, "interruption": {"strategy": "confirmed", "scope": "allowlist",
                                         "allowlist": ["alice"]}}, True),
            ({**opened, "interruption": {"strategy": "eventually"}}, False),
            ({**opened, "interruption": {"scope": "some"}}, False),
            ({**opened, "e2ee": True, "capabilities": ["e2ee", "bot_grant_update"]}, True),
            ({**opened, "capabilities": ["vision"]}, False),
            ({**opened, "occupants": ["alice"], "bot_identity": "assistant"}, True),
            ({**opened, "bot_grants": {"subscribe": True, "hidden": True}}, True),
            ({**opened, "bot_grants": {"vision": True}}, False),
            ({**opened, "vision": ["A diagram"]}, True),
            ({**opened, "vision": []}, False),
            ({**opened, "vision": [""]}, False),
            ({**opened, "close_room_on_detach": True, "close_providers": False}, True),
            ({**opened, "identity_address_keys": ["badge"],
              "identity_trusts_unasserted_metadata": True}, True),
            ({**opened, "recorder": None, "recording": {}}, True),
            ({**opened, "recorder": ""}, False),
            ({**opened, "vad": None}, True),
            ({**opened, "tools": {"lookup": {"gate": "held", "result": "found"}}}, True),
            ({**opened, "tools": {"lookup": {"fails": "no"}}, "speak_text_events": None}, True),
            ({**opened, "tools": {"lookup": {"gate": "held"}}}, False),
            ({**opened, "tools": {"lookup": {"result": "found", "fails": "no"}}}, False),
            ({**opened, "tools": {"lookup": {"returns": "found"}}}, False),
            ({**opened, "tool_policy": {"deny": ["erase"]}, "tool_timeout_seconds": None,
              "tool_timeouts": {"slow": 0.05}}, True),
            ({**opened, "tool_timeouts": {"slow": 0}}, False),
            ({"call": "conference.cancel", "channel_id": "conf", "call_ids": ["c1"]}, True),
            ({"call": "conference.cancel", "channel_id": "conf", "call_ids": []}, False),
            ({"call": "conference.cancel", "channel_id": "conf"}, False),
            ({"call": "conference.ensure_bot", "channel_id": "conf", "room_id": "r1",
              "expect": {"error": {"name": "capability_missing"}}}, True),
        ):
            with self.subTest(step=step):
                scenario = json.loads(fixture.read_text())
                scenario["steps"].append(step)
                self.assertEqual(validator.is_valid(scenario), valid)

    def test_a_conference_backend_is_faulted_minted_closed_and_announced(self) -> None:
        schema = json.loads((ROOT / "scenario.schema.json").read_text())
        validator = Draft202012Validator(schema)
        fixture = (
            ROOT
            / "scenarios/conference/a-mint-held-past-the-detach-s-budget-is-taken-back.json"
        )
        self.assertTrue(validator.is_valid(json.loads(fixture.read_text())))
        for member, value, valid in (
            ("faults", [{"method": "list_participants", "gate": "probing"}], True),
            ("faults", [{"method": "leave", "fail": "refused", "after": 1}], True),
            ("faults", [{"method": "list_participants"}], False),
            ("faults", [{"method": "participants", "fail": "refused"}], False),
            ("faults", [{"method": "leave", "gate": ""}], False),
            ("bot_joined_at", "2026-01-01T00:00:00", True),
            ("bot_joined_at", "", False),
        ):
            with self.subTest(member=member, value=value):
                scenario = json.loads(fixture.read_text())
                scenario["steps"][0][member] = value
                self.assertEqual(validator.is_valid(scenario), valid)
        for step, valid in (
            ({"call": "conference.fault", "channel_id": "conf", "method": "leave",
              "gate": "leaving", "ignores_cancel": True}, True),
            ({"call": "conference.fault", "channel_id": "conf", "method": "publish_audio",
              "gate": "publishing", "fail": "gone", "after": 1}, True),
            ({"call": "conference.fault", "channel_id": "conf", "method": "leave"}, False),
            ({"call": "conference.fault", "channel_id": "conf", "method": "leave",
              "fail": "refused", "after": -1}, False),
            ({"call": "conference.fault", "method": "leave", "fail": "refused"}, False),
            ({"call": "conference.mint", "channel_id": "conf", "room_id": "r1",
              "participant_id": "alice", "grants": {"moderate": True},
              "attributes": {"seat": "3"}, "organization_id": "org-a"}, True),
            ({"call": "conference.mint", "channel_id": "conf", "room_id": "r1",
              "participant_id": "alice", "grants": {"vision": True}}, False),
            ({"call": "conference.mint", "channel_id": "conf", "room_id": "r1",
              "participant_id": "alice", "attributes": {"seat": 3}}, False),
            ({"call": "conference.mint", "channel_id": "conf", "room_id": "r1"}, False),
            ({"call": "conference.close", "channel_id": "conf",
              "expect": {"error": "conference_close_failed"}}, True),
            ({"call": "conference.close"}, False),
            ({"call": "conference.read", "channel_id": "conf", "stage_calls": ["process"]}, True),
            ({"call": "conference.read", "channel_id": "conf", "stage_calls": []}, False),
            ({"call": "conference.ensure_bot", "channel_id": "conf", "room_id": "r1",
              "expect": {"error": "backend_failed"}}, True),
            ({"call": "conference.mint", "channel_id": "conf", "room_id": "r1",
              "participant_id": "alice", "expect": {"error": "room_not_attached"}}, True),
            ({"call": "conference.open", "channel_id": "conf2", "room_id": "r1",
              "expect": {"error": "conference_already_attached"}}, True),
        ):
            with self.subTest(step=step):
                scenario = json.loads(fixture.read_text())
                scenario["steps"].append(step)
                self.assertEqual(validator.is_valid(scenario), valid)
        scenario = json.loads(fixture.read_text())
        scenario["expect"] = {"media_events": {"r1": ["conference_started"]}}
        self.assertTrue(validator.is_valid(scenario))
        scenario["expect"] = {"media_events": ["conference_started"]}
        self.assertFalse(validator.is_valid(scenario))

    def test_a_video_channel_scripts_its_stages_bridge_recorder_and_calls(self) -> None:
        schema = json.loads((ROOT / "scenario.schema.json").read_text())
        validator = Draft202012Validator(schema)
        fixture = ROOT / "scenarios/video/transforms-run-chained-in-their-configured-order.json"
        self.assertTrue(validator.is_valid(json.loads(fixture.read_text())))
        for member, value, valid in (
            ("vision_labels", [["cat", "mat"], []], True),
            ("vision_labels", ["cat"], False),
            ("vision_interval_ms", 0, True),
            ("vision_interval_ms", -1, False),
            ("transforms", [{"name": "first"}, {"name": "second", "data": "AAAA"}], True),
            ("transforms", [{"data": "AAAA"}], False),
            ("filters", [{"name": "cover", "data": "AA=="}], False),
            ("filters", [{"name": "cover", "replace": "AAAA"}], False),
            ("recorder", {}, True),
            ("recorder", {"refuses": ["bob"]}, True),
            ("recorder", {"refuses": "bob"}, False),
            ("bridge", {"enabled": False, "max_participants": 2}, True),
            ("bridge", {"keyframe_interval_s": 0, "keyframe_wait_s": 0.5}, True),
            ("bridge", {"keyframe_wait_s": -1}, False),
            ("bridge", {"mixing_strategy": "mix"}, False),
        ):
            with self.subTest(member=member, value=value):
                scenario = json.loads(fixture.read_text())
                scenario["steps"][0][member] = value
                self.assertEqual(validator.is_valid(scenario), valid)
        for step, valid in (
            ({"call": "video.frame", "channel_id": "camera", "participant_id": "alice",
              "sequence": 2, "data": "BAUG", "keyframe": False}, True),
            ({"call": "video.frame", "channel_id": "camera", "participant_id": "alice",
              "sequence": 2, "data": "BAUG", "keyframe": "no"}, False),
            ({"call": "video.join", "channel_id": "camera", "participant_id": "carol"}, True),
            ({"call": "video.join", "channel_id": "camera"}, False),
            ({"call": "av.open", "room_id": "r1", "channel_id": "phone",
              "participants": ["alice"], "video": ["alice"], "video_later": ["alice"],
              "avatar": True, "tts": None}, True),
            ({"call": "av.open", "room_id": "r1", "channel_id": "phone",
              "participants": []}, False),
            ({"call": "av.open", "room_id": "r1", "channel_id": "phone",
              "participants": ["alice"], "avatar": "yes"}, False),
            ({"call": "video.replace", "channel_id": "camera", "participant_id": "bob",
              "replaces": "alice"}, True),
            ({"call": "video.replace", "channel_id": "camera", "participant_id": "bob"}, False),
            ({"call": "av.webrtc", "offer": "o", "answer": "a", "session_id": "s"}, True),
            ({"call": "av.webrtc", "offer": "o", "answer": "a", "session_id": "s",
              "video": "yes"}, False),
            ({"call": "av.webrtc", "offer": "o", "session_id": "s"}, False),
            ({"call": "av.record_session", "room_id": "r1", "channel_id": "phone",
              "participant_id": "alice", "realtime": True, "refuse": False}, True),
            ({"call": "av.record_session", "room_id": "r1", "channel_id": "phone",
              "participant_id": "alice", "realtime": "yes", "refuse": False}, False),
            ({"call": "av.incoming_video", "room_id": "r1", "channel_id": "camera",
              "voice_channel_id": "phone", "origin_room_id": "lobby", "participant_id": "alice"}, True),
            ({"call": "av.incoming_video", "room_id": "r1", "channel_id": "camera",
              "voice_channel_id": "phone", "participant_id": "alice"}, False),
            ({"call": "av.video_live", "channel_id": "phone", "participant_id": "alice"}, True),
            ({"call": "av.video_connect", "channel_id": "phone", "participant_id": "dave",
              "expect": {"error": "not_supported"}}, True),
            ({"call": "av.video_disconnect", "channel_id": "phone"}, False),
            ({"call": "av.read", "channel_id": "phone"}, True),
            ({"call": "av.read"}, False),
            ({"call": "realtime.vision", "channel_id": "rt", "room_id": "r1",
              "context_prefix": "The camera shows:"}, True),
            ({"call": "realtime.vision", "channel_id": "rt"}, False),
        ):
            with self.subTest(step=step):
                scenario = json.loads(fixture.read_text())
                scenario["steps"].append(step)
                self.assertEqual(validator.is_valid(scenario), valid)

    def test_spans_traces_and_auditors_state_their_members(self) -> None:
        schema = json.loads((ROOT / "scenario.schema.json").read_text())
        validator = Draft202012Validator(schema)
        fixture = (
            ROOT
            / "scenarios/telemetry"
            / "the-delivery-cursor-s-store-spans-are-children-of-their-message-s-inbound-span.json"
        )
        self.assertTrue(validator.is_valid(json.loads(fixture.read_text())))
        spans = {"call": "telemetry.spans", "site": "owner", "kind": "store.query"}
        entry = {"ts": "2026-01-01T00:00:00+00:00", "type": "error", "content": "x"}
        for step, valid in (
            ({**spans, "name": "store.get_delivered_index"}, True),
            ({**spans, "kind": "delegation", "distinct": ["status"]}, True),
            ({**spans, "kind": "framework.delivery"}, False),
            ({**spans, "distinct": []}, False),
            ({**spans, "distinct": ["kind"]}, False),
            ({"call": "telemetry.reset", "site": "executor/worker"}, True),
            ({"call": "telemetry.reset", "site": "everywhere"}, False),
            ({"call": "channel.on_trace", "channel_id": "ws", "callback": "seen"}, True),
            ({"call": "channel.on_trace", "channel_id": "ws", "callback": "seen",
              "protocols": None, "async": True, "gate": "held"}, True),
            ({"call": "channel.on_trace", "channel_id": "ws", "callback": "seen",
              "gate": "held"}, False),
            ({"call": "channel.on_trace", "channel_id": "ws", "callback": "Seen"}, False),
            ({"call": "channel.trace_enabled", "channel_id": "ws"}, True),
            ({"call": "channel.trace_enabled"}, False),
            ({"call": "session_audit.record", "entry": entry}, True),
            ({"call": "session_audit.record", "entry": {**entry, "level": "x"}}, False),
            ({"call": "session_audit.record", "entry": {"type": "error"}}, False),
        ):
            with self.subTest(step=step):
                scenario = json.loads(fixture.read_text())
                scenario["steps"].append(step)
                self.assertEqual(validator.is_valid(scenario), valid)
        line = {"ts": "t", "type": "error", "content": "x"}
        for change, valid in (
            (lambda s: s["setup"]["kit"].pop("telemetry"), False),
            (lambda s: s["setup"]["kit"].update(telemetry=False), False),
            (lambda s: s["setup"].update(audit_files={"nested": True}), True),
            (lambda s: s["setup"].update(audit_files={"lines": {"session_audit": [line]}}), True),
            (lambda s: s["setup"].update(audit_files={"lines": {}}), False),
            (lambda s: s["setup"].update(audit_files={"nested": True, "unwritable": True}), False),
            (lambda s: s["setup"].update(audit_files={}), False),
            (lambda s: s["setup"]["channels"].append(
                {"id": "a", "type": "ai", "audit": "own_auditor"}), True),
            (lambda s: s["setup"]["channels"].append(
                {"id": "a", "type": "ai", "audit": "elsewhere"}), False),
            (lambda s: s["expect"].update(own_audit=[], trace_callbacks={"seen": []}), True),
        ):
            with self.subTest(change=change):
                candidate = json.loads(fixture.read_text())
                change(candidate)
                self.assertEqual(validator.is_valid(candidate), valid)

    def test_a_delivery_strategy_a_process_store_and_a_native_raise_state_their_members(
        self,
    ) -> None:
        schema = json.loads((ROOT / "scenario.schema.json").read_text())
        validator = Draft202012Validator(schema)
        scenarios = ROOT / "scenarios"
        queued = scenarios / (
            "delivery-strategy/each-caller-gets-its-own-outcome-one-arriving-while-a-batch-"
            "is-delivered-too.json"
        )
        restart = scenarios / (
            "idempotency/a-process-local-store-forgets-a-publication-key-at-its-process-s-"
            "restart.json"
        )
        timeout = scenarios / "tools/a-timeout-a-handler-raises-itself-is-its-own-failure.json"
        for fixture in (queued, restart, timeout):
            self.assertTrue(validator.is_valid(json.loads(fixture.read_text())))
        deliver = {"call": "deliver", "room_id": "r", "content": "c"}
        for step, valid in (
            ({**deliver, "strategy": "queued", "separator": " | ", "buffer_ms": 0}, True),
            ({**deliver, "strategy": "wait_for_idle", "playback_timeout_ms": 50}, True),
            ({**deliver, "strategy": "wait_for_idle", "separator": " | "}, False),
            ({**deliver, "buffer_ms": 0}, False),
            ({**deliver, "strategy": "immediate", "buffer_ms": 0}, False),
            ({**deliver, "kit": "p2"}, True),
            ({"call": "tool_context.read"}, True),
            ({"call": "delivery_backend.get_queue_depth"}, True),
            ({"call": "delivery_backend.dequeue", "batch_size": 2, "timeout_ms": 0}, True),
            ({"call": "delivery_backend.dequeue", "batch_size": 0}, False),
        ):
            with self.subTest(step=step):
                scenario = json.loads(queued.read_text())
                scenario["steps"].append(step)
                self.assertEqual(validator.is_valid(scenario), valid)
        for spec, valid in (
            ({"kind": "queued", "separator": " | ", "buffer_ms": 0}, True),
            ({"kind": "scripted"}, True),
            ({"kind": "batched"}, False),
            ({"kind": "immediate"}, False),
            ({"separator": " | "}, False),
            ({"kind": "wait_for_idle", "separator": " | "}, False),
            ({"kind": "scripted", "buffer_ms": 0}, False),
        ):
            with self.subTest(strategy=spec):
                candidate = json.loads(queued.read_text())
                candidate["setup"]["kit"]["delivery_strategy"] = spec
                self.assertEqual(validator.is_valid(candidate), valid)
        for store, valid in (("own", True), ("shared", True), ("local", False)):
            with self.subTest(store=store):
                candidate = json.loads(restart.read_text())
                candidate["setup"]["processes"][0]["store"] = store
                self.assertEqual(validator.is_valid(candidate), valid)
        for native, valid in (
            ({"kind": "TimeoutError", "message": "m"}, True),
            ({"kind": "ValueError", "message": "m"}, False),
            ({"kind": "TimeoutError"}, False),
        ):
            with self.subTest(native=native):
                candidate = json.loads(timeout.read_text())
                candidate["setup"]["channels"][1]["tools"][0]["raises_native"] = native
                self.assertEqual(validator.is_valid(candidate), valid)
        candidate = json.loads(timeout.read_text())
        candidate["setup"]["channels"][1]["tools"][0]["returns"] = "both"
        self.assertFalse(validator.is_valid(candidate))

    def test_named_sessions_an_injection_script_and_voice_reservations_state_their_members(
        self,
    ) -> None:
        schema = json.loads((ROOT / "scenario.schema.json").read_text())
        validator = Draft202012Validator(schema)
        scenarios = ROOT / "scenarios"
        retried = scenarios / (
            "realtime/a-queued-injection-is-retried-only-after-an-explicit-retryable-not-sent.json"
        )
        unsupported = scenarios / (
            "realtime/a-store-without-voice-reservations-refuses-a-keyed-injection-before-"
            "sending.json"
        )
        for fixture in (retried, unsupported):
            self.assertTrue(validator.is_valid(json.loads(fixture.read_text())))
        start = {"call": "realtime.start", "channel_id": "rt", "room_id": "r1",
                 "participant_id": "alice"}
        record = {"room_id": "r1", "channel_id": "rt", "session_id": "s1",
                  "idempotency_key": "k", "content_hash": "h"}
        for step, valid in (
            ({**start, "session_id": "s9"}, True),
            ({**start, "session_id": ""}, False),
            ({"call": "realtime.end", "channel_id": "rt", "session_id": "s1"}, True),
            ({**start, "session_id": "s9", "kit": "p2"}, True),
            ({"call": "store.get_voice_delivery", "room_id": "r1", "channel_id": "rt",
              "session_id": "s1", "idempotency_key": "k"}, True),
            ({"call": "store.get_voice_delivery", "room_id": "r1", "key_hash": "x"}, False),
            ({"call": "store.claim_voice_delivery", "record": record}, True),
            ({"call": "store.claim_voice_delivery", "record": {**record, "key": "k"}}, False),
            ({"call": "store.complete_voice_delivery",
              "record": {**record, "attempt_id": "a1", "outcome": {"status": "sent"}}}, True),
            ({"call": "store.complete_voice_delivery", "record": record}, True),
            ({"call": "store.complete_voice_delivery"}, False),
            ({"store_fault": "claim_voice_delivery", "gate": "g"}, True),
            ({"store_fault": "complete_voice_delivery", "fail": "lost"}, True),
            ({"store_fault": "reserve_voice_delivery", "fail": "lost"}, False),
        ):
            with self.subTest(step=step):
                scenario = json.loads(retried.read_text())
                scenario["steps"].append(step)
                self.assertEqual(validator.is_valid(scenario), valid)
        for script, valid in (
            ([{"gate": "g", "fails": "lost"}, {"result": {"status": "unknown"}}, {}], True),
            ([{"result": None}], True),
            ([], False),
            ([{"result": {"status": "sent"}, "fails": "lost"}], False),
            ([{"result": {"status": "queued"}}], False),
            ([{"fails": ""}], False),
            ([{"delay_ms": 5}], False),
        ):
            with self.subTest(script=script):
                candidate = json.loads(retried.read_text())
                candidate["setup"]["channels"][0]["realtime"]["inject_script"] = script
                self.assertEqual(validator.is_valid(candidate), valid)
        candidate = json.loads(retried.read_text())
        candidate["setup"]["channels"][0]["realtime"]["inject_result"] = {"status": "sent"}
        self.assertFalse(validator.is_valid(candidate))
        for kit, valid in (
            ({"store_voice_reservations": False}, True),
            ({"store_voice_reservations": True}, False),
            ({"delivery_backend": {"redelivers_acknowledged": True}}, True),
            ({"delivery_backend": {"redelivers_acknowledged": False}}, False),
        ):
            with self.subTest(kit=kit):
                candidate = json.loads(unsupported.read_text())
                candidate["setup"]["kit"] = kit
                self.assertEqual(validator.is_valid(candidate), valid)

    def test_a_task_runner_a_completion_callback_and_a_cache_write_state_their_members(
        self,
    ) -> None:
        schema = json.loads((ROOT / "scenario.schema.json").read_text())
        validator = Draft202012Validator(schema)
        fixture = (
            ROOT
            / "scenarios/tasks"
            / "a-task-its-runner-refuses-ends-failed-once-wherever-its-end-is-read.json"
        )
        self.assertTrue(validator.is_valid(json.loads(fixture.read_text())))
        delegate = {"call": "delegate", "room_id": "r", "agent_id": "w", "task": "t"}
        put = {"call": "task_cache.put", "handler": "h", "room_id": "r", "agent_id": "w",
               "task": "t", "result": {"status": "completed"}}
        for step, valid in (
            ({**delegate, "on_complete": {"name": "done", "gate": "ending"}}, True),
            ({**delegate, "on_complete": {"gate": "ending"}}, False),
            ({**delegate, "on_complete": {"name": "Done"}}, False),
            ({**delegate, "on_complete": {"name": "done", "cut": True}}, False),
            ({"call": "task_runner.close"}, True),
            (put, True),
            ({**put, "context": {"repo": "r"}}, True),
            ({**put, "result": "done"}, False),
            ({key: value for key, value in put.items() if key != "result"}, False),
            ({**delegate, "expect": {"error": "runner_failed"}}, True),
        ):
            with self.subTest(step=step):
                scenario = json.loads(fixture.read_text())
                scenario["steps"].append(step)
                self.assertEqual(validator.is_valid(scenario), valid)
        for change, valid in (
            (lambda s: s["setup"]["kit"].update(task_runner={"refuses": "full"}), True),
            (lambda s: s["setup"]["kit"].update(task_runner={}), False),
            (lambda s: s["setup"]["kit"].update(task_runner={"refuses": ""}), False),
            (lambda s: s["setup"]["kit"].update(task_runner={"refuses": "x", "gate": "g"}), False),
            (lambda s: s["expect"].update(completions={"done": []}), True),
        ):
            with self.subTest(change=change):
                candidate = json.loads(fixture.read_text())
                change(candidate)
                self.assertEqual(validator.is_valid(candidate), valid)

    def test_a_speak_policy_is_scripted_or_the_classifier_s_and_so_is_a_dispatch(self) -> None:
        schema = json.loads((ROOT / "scenario.schema.json").read_text())
        validator = Draft202012Validator(schema)
        fixture = ROOT / (
            "scenarios/speaking/the-classifier-policy-asks-its-questions-in-one-call-over-the-"
            "turn-named-by-speaker.json"
        )
        self.assertTrue(validator.is_valid(json.loads(fixture.read_text())))
        scripted = {"decisions": [{"decision": {"mode": "speak"}}]}
        classifier = {"classifier": {"calls": [{"answers": {"hush": 0.9}}]}, "agent_name": "Nova"}
        choice = {"instructions": "?", "options": {"a": "", "b": ""}}
        for policy, valid in (
            (classifier, True),
            ({"classifier": classifier["classifier"]}, False),
            ({**classifier, **scripted}, False),
            ({**scripted, "agent_name": "Nova"}, False),
            ({**scripted, "answer_only": {"people": ["Alice"]}}, True),
            ({**classifier, "answer_only": {"people": ["Alice"]}}, True),
            ({**scripted, "answer_only": {"people": []}}, False),
            ({"classifier": {"calls": [{"answers": {}, "fail": "down"}]}, "agent_name": "Nova"}, False),
            ({"classifier": {"calls": [{"fail": "down", "gate": "g"}]}, "agent_name": "Nova"}, True),
            ({"classifier": {"calls": []}, "agent_name": "Nova"}, False),
            ({**classifier, "questions": {"hush": choice}}, True),
            ({**classifier, "questions": {"hush": {**choice, "options": {"a": ""}}}}, False),
            ({**classifier, "questions": {"hush": {"instructions": "?", "levels": ["a", "b"],
                                                  "yes": "y"}}}, False),
            ({**classifier, "languages": {"French": "Réponds en français."}, "history": 1,
              "proactivity": 0.3}, True),
            ({**classifier, "composition": {"decision": {"mode": "offer"}}}, True),
            ({**classifier, "composition": {"decision": {"mode": "speak", "final": True}}}, False),
        ):
            with self.subTest(policy=policy):
                scenario = json.loads(fixture.read_text())
                scenario["setup"]["channels"][1]["speak_policy"] = policy
                self.assertEqual(validator.is_valid(scenario), valid)
        for thinker, valid in (
            ({"llm": {"model": {"rounds": [{"text": "{}"}]}, "instructions": "Think.",
                      "timeout_ms": 500}}, True),
            ({"llm": {"instructions": "Think."}}, False),
            ({"llm": {"model": {"rounds": []}, "max_tokens": -1}}, False),
            ({"llm": {"model": {"rounds": []}}, "thoughts": [{"thought": {}}]}, False),
        ):
            with self.subTest(thinker=thinker):
                scenario = json.loads(fixture.read_text())
                scenario["setup"]["channels"][1]["thinker"] = thinker
                self.assertEqual(validator.is_valid(scenario), valid)
        dispatching = ROOT / (
            "scenarios/discussion/the-classifier-dispatch-picks-the-likeliest-candidates-above-"
            "its-threshold.json"
        )
        self.assertTrue(validator.is_valid(json.loads(dispatching.read_text())))
        for features, dispatch, valid in (
            (None, None, False),
            (["voice"], None, False),
            (["classifier_dispatch"], {"classifier": {"calls": [{"answers": {}}]},
                                       "threshold": 0.7, "max_agents": 1, "recent": 2}, True),
            (["classifier_dispatch"], {"classifier": {"calls": [{"answers": {}}]},
                                       "decisions": [["dev"]]}, False),
            (None, {"decisions": [["dev"]]}, True),
        ):
            with self.subTest(features=features, dispatch=dispatch):
                scenario = json.loads(dispatching.read_text())
                scenario.pop("requires_features")
                if features is not None:
                    scenario["requires_features"] = features
                if dispatch is not None:
                    scenario["setup"]["strategies"][0]["discussion"]["dispatch"] = dispatch
                self.assertEqual(validator.is_valid(scenario), valid)

    def test_small_members_of_scripted_agents_and_channels(self) -> None:
        schema = json.loads((ROOT / "scenario.schema.json").read_text())
        validator = Draft202012Validator(schema)
        agents = ROOT / "scenarios/tools/a-required-intent-is-listed-in-each-schema-s-required-list.json"
        self.assertTrue(validator.is_valid(json.loads(agents.read_text())))
        for members, valid in (
            ({"tool_call_intents_only": ["shell"]}, True),
            ({"tool_call_intents_only": "shell"}, False),
            ({"tool_call_intents_required": "yes"}, False),
            ({"serving": "neither"}, True),
            ({"serving": "both"}, False),
            ({"serving": "both", "router": {"turns": ["agent"]}}, True),
            ({"serving": "provider"}, False),
            ({"router": {"turns": [None], "name": "picker"}}, True),
            ({"router": {"turns": [None], "name": 3}}, False),
            ({"steers_room_turns": True, "serializes_room_turns": True}, False),
        ):
            with self.subTest(members=members):
                scenario = json.loads(agents.read_text())
                scenario["requires_features"] = ["serving_arguments"]
                scenario["setup"]["channels"][1].update(members)
                self.assertEqual(validator.is_valid(scenario), valid)
        scenario = json.loads(agents.read_text())
        scenario["setup"]["channels"][1]["serving"] = "neither"
        self.assertFalse(validator.is_valid(scenario))
        for model, valid in (
            ({"stream_text_only": True, "rounds": [{"deltas": ["a"]}]}, True),
            ({"stream_text_only": True, "streaming": True, "rounds": []}, False),
            ({"stream_text_only": True, "rounds": [{"thinking": ["a"]}]}, False),
            ({"refuses_images": True, "rounds": []}, True),
            ({"refuses_images": "yes", "rounds": []}, False),
        ):
            with self.subTest(model=model):
                scenario = json.loads(agents.read_text())
                scenario["setup"]["channels"][1]["model"] = model
                self.assertEqual(validator.is_valid(scenario), valid)
        channels = ROOT / (
            "scenarios/streaming/a-channel-that-keeps-the-default-reader-is-delivered-the-whole-"
            "text-once.json"
        )
        self.assertTrue(validator.is_valid(json.loads(channels.read_text())))
        for members, valid in (
            ({"deliver_cut": [{"fail": "cut refused"}]}, True),
            ({"default_deliver_stream": False}, False),
            ({"reads_usage": True}, False),
            ({"deliver_stream": [{"stop_after": "a"}]}, False),
            ({"streams": False}, False),
            ({"steers_room_turns": True, "serializes_room_turns": False}, True),
            ({"steers_room_turns": True}, False),
            ({"serving": "neither"}, False),
        ):
            with self.subTest(members=members):
                scenario = json.loads(channels.read_text())
                scenario["setup"]["channels"][0].update(members)
                self.assertEqual(validator.is_valid(scenario), valid)
        for reader, valid in (
            ({"key": "files", "fails_on": "broken"}, True),
            ({"key": "files", "fails_on": 1}, False),
        ):
            with self.subTest(reader=reader):
                scenario = json.loads(channels.read_text())
                scenario["setup"]["kit"] = {"attached_media": reader}
                self.assertEqual(validator.is_valid(scenario), valid)
        hooked = ROOT / "scenarios/tools/a-round-hook-s-modify-without-an-event-is-an-unusable-result.json"
        self.assertTrue(validator.is_valid(json.loads(hooked.read_text())))
        for invalid, trigger, valid in (
            ({"kind": "missing_payload", "tasks": []}, "after_tool_round", False),
            ({"kind": "no_result"}, "after_tool_round", False),
            ({"kind": "missing_payload"}, "on_ai_response", False),
        ):
            with self.subTest(invalid=invalid, trigger=trigger):
                scenario = json.loads(hooked.read_text())
                hook = scenario["setup"]["hooks"][0]
                hook["trigger"] = trigger
                hook["reactions"] = [{"invalid_result": invalid}]
                self.assertEqual(validator.is_valid(scenario), valid)
        for output, valid in (({"responded": False}, True), ({"responded": "no"}, False)):
            with self.subTest(output=output):
                scenario = json.loads(channels.read_text())
                scenario["setup"]["channels"][1] = {
                    "id": "bot",
                    "type": "ai",
                    "on_event": [{"respond": [], "output": output}],
                }
                self.assertEqual(validator.is_valid(scenario), valid)

    def test_small_core_fixtures_and_calls_below_the_kit_state_their_members(self) -> None:
        schema = json.loads((ROOT / "scenario.schema.json").read_text())
        validator = Draft202012Validator(schema)
        sources = ROOT / "scenarios/sources/a-source-whose-runs-fail-is-given-up-after-its-last-restart.json"
        self.assertTrue(validator.is_valid(json.loads(sources.read_text())))
        for source, valid in (
            ({"channel_id": "sms", "max_restart_attempts": 2}, True),
            ({"channel_id": "sms", "max_restart_attempts": 0}, False),
            ({"channel_id": "sms", "start": [{"connect": True, "emit": [
                {"channel_id": "sms", "sender_id": "u1", "content": {"type": "text", "body": "hi"}}]}]}, True),
            ({"channel_id": "sms", "start": [{"connect": False}]}, False),
            ({"channel_id": "sms", "start": [{"gate": "ends", "connect": True, "end": True}]}, True),
            ({"channel_id": "sms", "start": [{"end": False}]}, False),
            ({"channel_id": "sms", "start": [{"fail": "down", "end": True}]}, False),
            ({"channel_id": "sms", "start": [{"emit": []}]}, False),
            ({"channel_id": "sms", "start": [{"emit": [{"channel_id": "sms"}]}]}, False),
            ({"channel_id": "sms", "stop": [{"connect": True}]}, False),
        ):
            with self.subTest(source=source):
                scenario = json.loads(sources.read_text())
                scenario["steps"][0]["source"] = source
                self.assertEqual(validator.is_valid(scenario), valid)
        scenario = json.loads(sources.read_text())
        del scenario["steps"][0]["source"]
        self.assertFalse(validator.is_valid(scenario))
        for step, valid in (
            ({"call": "detach_source", "channel_id": "sms"}, True),
            ({"call": "detach_source"}, False),
            ({"wait_for": "first", "times": 2}, True),
            ({"wait_for": "first", "times": 0}, False),
            ({"call": "locks.read"}, True),
            ({"call": "strategy.install", "room_id": "room-1", "strategy": "team"}, True),
            ({"call": "strategy.install", "room_id": "room-1"}, False),
            ({"call": "channel.steer", "channel_id": "ai", "directive": {"type": "cancel"}, "room_id": "room-1"}, True),
            ({"call": "channel.steer", "channel_id": "ai"}, False),
            ({"call": "realtime_backend.publish_to_room", "room_id": "room-1", "type": "typing_start", "user_id": "u1", "id": "a"}, True),
            ({"call": "realtime_backend.publish_to_room", "room_id": "room-1", "type": "typing", "user_id": "u1"}, False),
            ({"call": "realtime_backend.publish_to_room", "room_id": "room-1", "type": "typing_start"}, False),
            ({"call": "subscribe_room", "room_id": "room-1", "subscriber": "slow", "hold_gate": "held"}, True),
            ({"call": "subscribe_room", "room_id": "room-1", "subscriber": "slow", "hold_gate": "Held-1"}, False),
        ):
            with self.subTest(step=step):
                scenario = json.loads(sources.read_text())
                scenario["steps"].append(step)
                self.assertEqual(validator.is_valid(scenario), valid)
        for handler, valid in (
            ({"event": "ai_response", "reactions": [{"spawn": {"gate": "late", "do": []}}]}, True),
            ({"event": "ai_response", "reactions": [{"spawn": {"fail": "no"}}]}, False),
            ({"event": "ai_response", "reactions": [{"fail": "no"}]}, False),
            (
                {
                    "event": "ai_response",
                    "reactions": [
                        {"registers": [{"event": "ai_response", "reactions": [{"do": []}]}]}
                    ],
                },
                True,
            ),
            ({"event": "ai_response", "reactions": [{"registers": [{"event": "ai_response"}]}]}, False),
            ({"event": "ai_response", "reactions": [{"registers": {"event": "ai_response"}}]}, False),
        ):
            with self.subTest(handler=handler):
                scenario = json.loads(sources.read_text())
                scenario["setup"]["event_handlers"] = [handler]
                self.assertEqual(validator.is_valid(scenario), valid)
        for kit, valid in (
            ({"realtime": {"max_queue_size": 2}}, True),
            ({"realtime": {"publish_gate": "stuck"}}, True),
            ({"realtime": {"max_queue_size": 0}}, False),
            ({"realtime": {}}, False),
            ({"realtime": {"bound": 2}}, False),
            ({"lock_manager": {"kind": "recording"}}, True),
            ({"lock_manager": {"kind": "recording", "release_error": "lost"}}, False),
            ({"lock_manager": {"kind": "shared"}}, False),
        ):
            with self.subTest(kit=kit):
                scenario = json.loads(sources.read_text())
                scenario["setup"]["kit"] = kit
                self.assertEqual(validator.is_valid(scenario), valid)
        for process, valid in (
            ({"id": "p2", "verification_policy": {"ttl_ms": 600}}, True),
            ({"id": "p2", "verification_policy": {"ttl_ms": 0}}, False),
            ({"id": "p2", "verification_policy": {"ttl": 600}}, False),
        ):
            with self.subTest(process=process):
                scenario = json.loads(sources.read_text())
                scenario["setup"]["processes"] = [process]
                self.assertEqual(validator.is_valid(scenario), valid)
        agents = ROOT / "scenarios/turn-tool-timeouts/a-tool-loop-past-its-bound-ends-with-the-reason-timeout.json"
        self.assertTrue(validator.is_valid(json.loads(agents.read_text())))
        for bound, valid in ((100, True), (None, True), (0, False), ("100", False)):
            with self.subTest(bound=bound):
                scenario = json.loads(agents.read_text())
                scenario["setup"]["channels"][1]["tool_loop_timeout_ms"] = bound
                self.assertEqual(validator.is_valid(scenario), valid)
        scenario = json.loads(agents.read_text())
        scenario["setup"]["channels"][0]["tool_loop_timeout_ms"] = 100
        self.assertFalse(validator.is_valid(scenario))

    def test_the_status_bus_agents_handoff_and_memories_of_section_19_state_their_members(
        self,
    ) -> None:
        schema = json.loads((ROOT / "scenario.schema.json").read_text())
        validator = Draft202012Validator(schema)
        fixture = ROOT / "scenarios/status/a-subscriber-is-handed-each-entry-until-it-unsubscribes.json"
        self.assertTrue(validator.is_valid(json.loads(fixture.read_text())))
        post = {"call": "status.post", "agent_id": "a", "action": "x", "status": "ok"}
        for step, valid in (
            ({**post, "wait": False}, True),
            ({**post, "wait": "no"}, False),
            ({"call": "status.subscribe", "subscriber": "s", "gate": "g"}, True),
            ({"call": "status.subscribe"}, False),
            ({"call": "status.unsubscribe", "subscriber": "s"}, True),
            ({"call": "status.unsubscribe"}, False),
            ({"call": "status.has_completed"}, True),
            ({"call": "status.has_completed", "agent_id": None}, True),
            ({"call": "status.has_completed", "agent_id": 1}, False),
            ({"call": "agent.build_identity_block", "channel_id": "a", "language": "fr"}, True),
            ({"call": "agent.build_identity_block"}, False),
            ({"call": "handoff_handler", "handler": "h", "router": {}, "agents": ["a"]}, True),
            ({"call": "handoff_handler", "handler": "h", "router": {}, "agents": "a"}, False),
        ):
            with self.subTest(step=step):
                scenario = json.loads(fixture.read_text())
                scenario["steps"].append(step)
                self.assertEqual(validator.is_valid(scenario), valid)
        custom = {"name": "vip", "answers": [False, True]}
        rule = {"agent_id": "a", "conditions": {"custom": custom}}
        memory = {"handoff": True, "records_footprint": True, "ingest_gate": "g"}
        summarizing = {"max_context_tokens": 700, "summary_cache_ttl_ms": 0}
        agent = {"id": "a", "type": "ai", "agent": {"role": "R"}}
        for change, valid in (
            (lambda s: s["setup"].update(channels=[{**agent, "model": None}]), True),
            (lambda s: s["setup"].update(channels=[{**agent, "model": {"rounds": []},
                                                    "memory": memory}]), True),
            (lambda s: s["setup"].update(channels=[{**agent, "model": {"rounds": []},
                                                    "memory": {"handoff": "yes"}}]), False),
            (lambda s: s["setup"].update(channels=[{**agent, "model": {"rounds": []},
                                                    "memory": {"summarizing": summarizing}}]),
             True),
            (lambda s: s["setup"].update(channels=[{**agent, "model": {"rounds": []},
                                                    "declared": True,
                                                    "takes_owner_tools": False}]), True),
            (lambda s: s["setup"].update(hooks=[{"name": "r", "trigger": "before_broadcast",
                                                 "router": {"rules": [rule]}}]), True),
            (lambda s: s["setup"].update(hooks=[{"name": "r", "trigger": "before_broadcast",
                                                 "router": {"rules": [{**rule, "conditions": {
                                                     "custom": {"answers": []}}}]}}]), False),
            (lambda s: s["setup"].update(strategies=[{"id": "s",
                                                      "uninstall": {"fail": "no"}}]), True),
            (lambda s: s["setup"].update(strategies=[{"id": "s",
                                                      "uninstall": {"refuse": "no"}}]), False),
            (lambda s: s.update(expect={"status_subscribers": {"s": []},
                                        "custom_conditions": {"vip": []},
                                        "footprints": {"r1": {"a": []}}}), True),
        ):
            with self.subTest(change=change):
                candidate = json.loads(fixture.read_text())
                candidate.setdefault("setup", {})
                change(candidate)
                self.assertEqual(validator.is_valid(candidate), valid)
        for channel, valid in (
            ({"id": "a", "type": "ai", "model": None}, False),
            ({"id": "a", "type": "ai", "takes_owner_tools": False}, False),
            ({"id": "a", "type": "ai", "declared": True, "takes_owner_tools": False}, True),
        ):
            with self.subTest(channel=channel):
                candidate = json.loads(fixture.read_text())
                candidate["setup"] = {"channels": [channel]}
                self.assertEqual(validator.is_valid(candidate), valid)

    def test_platform_channels_their_read_and_their_provider_sends_state_their_members(
        self,
    ) -> None:
        schema = json.loads((ROOT / "scenario.schema.json").read_text())
        validator = Draft202012Validator(schema)
        fixture = ROOT / (
            "scenarios/transports/"
            "a-platform-channel-hands-its-provider-the-event-and-the-binding-s-recipient.json"
        )
        self.assertTrue(validator.is_valid(json.loads(fixture.read_text())))
        for channel, valid in (
            ({"id": "sms", "type": "sms", "platform": {"from_number": "+15550000001"}}, True),
            ({"id": "mail", "type": "email", "platform": {"from_address": "a@example.com"}}, True),
            ({"id": "rcs", "type": "rcs", "platform": {"fallback": False}}, True),
            ({"id": "rcs", "type": "rcs", "platform": {"fallback": "no"}}, False),
            ({"id": "cli", "type": "cli", "platform": {}}, True),
            ({"id": "hook", "type": "webhook", "platform": {}}, True),
            ({"id": "sms", "type": "sms", "platform": {"from_address": "a@example.com"}}, False),
            ({"id": "mail", "type": "email", "platform": {"fallback": True}}, False),
            ({"id": "ws", "type": "websocket", "platform": {}}, False),
            ({"id": "ai", "type": "ai", "platform": {}}, False),
            ({"id": "sms", "type": "sms", "platform": {"provider": "mock"}}, False),
            ({"id": "sms", "type": "sms", "platform": {}, "category": "transport"}, False),
            ({"id": "sms", "type": "sms", "platform": {}, "capabilities": {}}, False),
            ({"id": "sms", "type": "sms", "platform": {}, "deliver": [{"fail": "no"}]}, False),
        ):
            with self.subTest(channel=channel):
                candidate = json.loads(fixture.read_text())
                candidate["setup"]["channels"].append(channel)
                self.assertEqual(validator.is_valid(candidate), valid)
        candidate = json.loads(fixture.read_text())
        del candidate["requires_features"]
        self.assertFalse(validator.is_valid(candidate))
        candidate["setup"]["channels"] = [{"id": "ws", "type": "websocket"}]
        candidate["setup"]["rooms"] = []
        del candidate["expect"]
        self.assertTrue(validator.is_valid(candidate))
        candidate["steps"] = [
            {"call": "register_channel", "channel": {"id": "sms", "type": "sms", "platform": {}}}
        ]
        self.assertFalse(validator.is_valid(candidate))
        candidate["requires_features"] = ["transport_provider"]
        self.assertTrue(validator.is_valid(candidate))
        for step, valid in (
            ({"call": "channel.read", "channel_id": "sms"}, True),
            ({"call": "channel.read"}, False),
            ({"call": "channel.read", "channel_id": 3}, False),
        ):
            with self.subTest(step=step):
                candidate = json.loads(fixture.read_text())
                candidate["steps"].append(step)
                self.assertEqual(validator.is_valid(candidate), valid)
        for sends, valid in (
            ({"room-1": {"sms": [{"to": "+15550000002", "from": ""}]}}, True),
            ({"room-1": {"sms": "none"}}, False),
            ({"room-1": []}, False),
        ):
            with self.subTest(sends=sends):
                candidate = json.loads(fixture.read_text())
                candidate["expect"] = {"provider_sends": sends}
                self.assertEqual(validator.is_valid(candidate), valid)

    def test_websocket_channels_their_registry_calls_and_their_sends_state_their_members(
        self,
    ) -> None:
        schema = json.loads((ROOT / "scenario.schema.json").read_text())
        validator = Draft202012Validator(schema)
        fixture = ROOT / (
            "scenarios/transports/"
            "a-websocket-connection-reads-the-events-of-the-room-it-was-registered-for.json"
        )
        self.assertTrue(validator.is_valid(json.loads(fixture.read_text())))
        for channel, valid in (
            ({"id": "ws2", "type": "websocket", "websocket": {}}, True),
            ({"id": "ws2", "type": "sms", "websocket": {}}, False),
            ({"id": "ws2", "type": "websocket", "websocket": {"send_timeout_ms": 5}}, False),
            ({"id": "ws2", "type": "websocket", "websocket": {}, "streams": True}, False),
            ({"id": "ws2", "type": "websocket", "websocket": {}, "deliver": []}, False),
        ):
            with self.subTest(channel=channel):
                candidate = json.loads(fixture.read_text())
                candidate["setup"]["channels"].append(channel)
                self.assertEqual(validator.is_valid(candidate), valid)
        candidate = json.loads(fixture.read_text())
        del candidate["requires_features"]
        self.assertFalse(validator.is_valid(candidate))
        candidate["setup"]["channels"] = [{"id": "ws", "type": "websocket"}]
        candidate["setup"]["rooms"] = []
        candidate["steps"] = [{"idle": True}]
        del candidate["expect"]
        self.assertTrue(validator.is_valid(candidate))
        channel = {"id": "ws2", "type": "websocket", "websocket": {}}
        candidate["steps"] = [{"call": "register_channel", "channel": channel}]
        self.assertFalse(validator.is_valid(candidate))
        candidate["requires_features"] = ["websocket_channel"]
        self.assertTrue(validator.is_valid(candidate))
        del candidate["requires_features"]
        subscribe = {"call": "websocket.subscribe", "channel_id": "ws", "connection_id": "c1"}
        candidate["steps"] = [{**subscribe, "room_id": "r1"}]
        self.assertFalse(validator.is_valid(candidate))
        register = {
            "call": "websocket.register_connection",
            "channel_id": "ws",
            "connection_id": "c3",
            "room_id": "r1",
        }
        connection = {"channel_id": "ws", "connection_id": "c1"}
        for step, valid in (
            (register, True),
            ({**register, "organization_id": "acme", "record_as": "c3-first"}, True),
            ({**register, "stream_send_fn": [], "stream_record_as": "c3_stream"}, True),
            ({**register, "stream_record_as": 3}, False),
            ({**register, "send_fn": [{"when": {"room_id": "r1", "text": "Hi"}}]}, True),
            ({**register, "send_fn": [{"gate": "g", "fail": "gone", "repeat": True}]}, True),
            ({**register, "stream_send_fn": []}, True),
            ({**register, "stream_send_fn": [{"when": {"stream": "delta", "text": "Hi"}}]}, True),
            ({**register, "stream_send_fn": [{"when": {"stream": "chunk"}}]}, False),
            ({**register, "send_fn": [{"do": []}]}, False),
            ({**register, "send_fn": {"fail": "gone"}}, False),
            ({key: value for key, value in register.items() if key != "room_id"}, False),
            ({**register, "call": "connect_websocket"}, True),
            ({**connection, "call": "websocket.subscribe", "room_id": "r2"}, True),
            ({**connection, "call": "websocket.unsubscribe"}, False),
            ({**connection, "call": "websocket.unregister_connection"}, True),
            ({"call": "disconnect_websocket", "channel_id": "ws"}, False),
            ({**register, "expect": {"error": "connection_not_found"}}, True),
        ):
            with self.subTest(step=step):
                candidate = json.loads(fixture.read_text())
                candidate["steps"].append(step)
                self.assertEqual(validator.is_valid(candidate), valid)
        for sends, valid in (
            ({"ws": {"c1": [{"event": {"id": "r1#0"}}, {"stream": "start"}]}}, True),
            ({"ws": {"c1": "none"}}, False),
            ({"ws": []}, False),
        ):
            with self.subTest(sends=sends):
                candidate = json.loads(fixture.read_text())
                candidate["expect"] = {"websocket_sends": sends}
                self.assertEqual(validator.is_valid(candidate), valid)

    def test_strategies_agents_and_realtime_channels_on_voice_state_their_members(
        self,
    ) -> None:
        schema = json.loads((ROOT / "scenario.schema.json").read_text())
        validator = Draft202012Validator(schema)
        scenarios = ROOT / "scenarios"
        loop = scenarios / (
            "orchestration/an-async-loop-hands-its-outcome-back-as-an-instruction-to-the-"
            "session-that-called.json"
        )
        greeting = scenarios / (
            "voice/a-pipeline-s-handoff-greets-with-the-new-agent-after-the-farewell-in-its-"
            "room-alone.json"
        )
        served = scenarios / (
            "realtime/a-pipeline-session-serves-the-channel-s-skills-human-input-and-server-"
            "instructions.json"
        )
        for fixture in (loop, greeting, served):
            self.assertTrue(validator.is_valid(json.loads(fixture.read_text())))
        for flag, valid in ((True, True), (False, True), ("yes", False)):
            with self.subTest(async_delivery=flag):
                candidate = json.loads(loop.read_text())
                candidate["setup"]["strategies"][0]["loop"]["async_delivery"] = flag
                self.assertEqual(validator.is_valid(candidate), valid)
        tool_call = {"call": "realtime.tool_call", "channel_id": "rt", "call_id": "c9",
                     "name": "delegate_loop", "arguments": {}}
        for step, valid in (
            ({**tool_call, "session_id": "s1"}, True),
            ({**tool_call, "session_id": ""}, False),
            ({"call": "handoff.set_language", "handler": "h", "room_id": "r1",
              "language": "French", "channel_id": "rt"}, True),
            ({"call": "handoff.set_language", "handler": "h", "room_id": "r1",
              "language": "French", "channel_id": 3}, False),
        ):
            with self.subTest(step=step):
                candidate = json.loads(loop.read_text())
                candidate["steps"].append(step)
                self.assertEqual(validator.is_valid(candidate), valid)
        pipeline = {"agents": ["a", "b"], "voice_channel_id": "voice"}
        for members, valid in (
            (pipeline, True),
            ({**pipeline, "greet_on_handoff": True, "greeting_prompt": "Hi.",
              "farewell_prompt": "Bye."}, True),
            ({"agents": ["a"], "greet_on_handoff": True}, False),
            ({**pipeline, "farewell_prompt": "Bye."}, False),
            ({**pipeline, "voice_map": {}}, False),
        ):
            with self.subTest(pipeline=members):
                candidate = json.loads(greeting.read_text())
                candidate["setup"]["strategies"][0]["pipeline"] = members
                self.assertEqual(validator.is_valid(candidate), valid)
        for index, member, value, valid in (
            (1, "agent", {"role": "Sales", "voice": "a-voice"}, True),
            (1, "agent", {"role": "Sales", "voice": 7}, False),
            (1, "tool_handler", False, True),
            (1, "tool_handler", True, False),
        ):
            with self.subTest(member=member, value=value):
                candidate = json.loads(greeting.read_text())
                candidate["setup"]["channels"][index][member] = value
                self.assertEqual(validator.is_valid(candidate), valid)
        for member, value, valid in (
            ("human_input", {"tool_names": ["ask"], "timeout_ms": 1000}, True),
            ("human_input", {"tools": [{"name": "ask"}]}, False),
            ("server_instructions", {"docs": None, "files": "Read them."}, True),
            ("server_instructions", {"docs": 3}, False),
            ("tools", {"refund": {"result": "done", "declared": False}}, True),
            ("tools", {"refund": {"result": "done", "declared": True}}, False),
        ):
            with self.subTest(member=member, value=value):
                candidate = json.loads(served.read_text())
                candidate["setup"]["channels"][0]["realtime"][member] = value
                self.assertEqual(validator.is_valid(candidate), valid)
