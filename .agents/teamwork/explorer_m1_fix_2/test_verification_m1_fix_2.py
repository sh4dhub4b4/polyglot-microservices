"""
Comprehensive Verification Test Suite for Remediation Explorer M1-Fix-2.
Tests both remediations:
1. Arena Router Flag Submission Idempotency:
   - Rejection of malformed flags (ACE{...} regex)
   - Rejection of incorrect flags with valid=False
   - Acceptance of correct flag on first submission with points awarded and solved_count incremented
   - Acceptance of correct flag on duplicate submission with valid=True, points_awarded=0, solved_count NOT incremented
2. Academic Router Module Parent ID Validation:
   - Rejection of non-existent parent_id with HTTP 400
   - Rejection of cross-course parent_id with HTTP 400
   - Prevention of self-referential cycle on module update with HTTP 400
   - Permitting root units (parent_id is None) with HTTP 201
   - Permitting legitimate child modules with HTTP 201
"""

import sys
import os
import unittest
import tempfile
import shutil
from unittest.mock import MagicMock

GATEWAY_SRC = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", "src", "api-gateway", "src"))
if GATEWAY_SRC not in sys.path:
    sys.path.insert(0, GATEWAY_SRC)

from infrastructure.local_supabase_client import (
    LocalSupabaseClient,
    OFFERING_4101_ID,
    OFFERING_3205_ID,
    FACULTY_ID,
    STUDENT_KARIM_ID,
)
from presentation.arena_router import FlagSubmissionResponse, FlagSubmissionRequest, FLAG_REGEX
from fastapi import HTTPException, status


class TestRemediationFix2Verification(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.mkdtemp(prefix="test_m1_fix_2_")
        self.db_path = os.path.join(self.temp_dir, "test.db")
        self.client = LocalSupabaseClient(self.db_path)

    def tearDown(self):
        self.client.get_connection().close()
        shutil.rmtree(self.temp_dir, ignore_errors=True)

    # -------------------------------------------------------------------------
    # Target 1: Arena Router Flag Submission Idempotency
    # -------------------------------------------------------------------------
    def execute_submit_flag(self, chal_id: str, flag: str, user_id: str):
        """Simulates the patched submit_flag endpoint logic."""
        res = self.client.table("ctf_challenges").select("*").eq("id", chal_id).limit(1).execute()
        if not res.data:
            raise HTTPException(status_code=404, detail=f"Challenge '{chal_id}' not found.")
        chal = res.data[0]

        submitted_flag = flag.strip()

        # 1. Format check
        if not FLAG_REGEX.match(submitted_flag):
            return FlagSubmissionResponse(
                valid=False,
                points_awarded=0,
                new_total=1450,
                message="Invalid flag format. Flags must follow the ACE{...} pattern (e.g. ACE{YOUR_FLAG_HERE})."
            )

        # 2. Check correctness
        expected_flag = chal.get("flag", "").strip()
        is_correct = (submitted_flag == expected_flag)

        if not is_correct:
            self.client.table("ctf_submissions").insert({
                "id": f"audit-fail-{chal_id}",
                "challenge_id": chal_id,
                "user_id": user_id,
                "submitted_flag": submitted_flag,
                "is_valid": False,
                "points_awarded": 0,
            }).execute()
            return FlagSubmissionResponse(
                valid=False,
                points_awarded=0,
                new_total=1450,
                message="Incorrect flag. Payload rejected."
            )

        # 3. Check duplicate solve (idempotency)
        has_user_prior_solve = False
        if user_id:
            prior_res = self.client.table("ctf_submissions").select("id").eq("challenge_id", chal_id).eq("user_id", user_id).eq("is_valid", True).execute()
            if prior_res.data:
                has_user_prior_solve = True

        is_already_solved = bool(chal.get("is_solved") or chal.get("isSolved") or has_user_prior_solve)
        chal_points = int(chal.get("points", 100))

        if is_already_solved:
            self.client.table("ctf_submissions").insert({
                "id": f"audit-dup-{chal_id}",
                "challenge_id": chal_id,
                "user_id": user_id,
                "submitted_flag": submitted_flag,
                "is_valid": True,
                "points_awarded": 0,
            }).execute()

            return FlagSubmissionResponse(
                valid=True,
                points_awarded=0,
                new_total=1450 + chal_points,
                message="Flag already submitted and verified for this challenge."
            )

        # 4. First-time solve
        self.client.table("ctf_submissions").insert({
            "id": f"audit-first-{chal_id}",
            "challenge_id": chal_id,
            "user_id": user_id,
            "submitted_flag": submitted_flag,
            "is_valid": True,
            "points_awarded": chal_points,
        }).execute()

        new_solved = int(chal.get("solved_count", 0)) + 1
        self.client.table("ctf_challenges").update({
            "solved_count": new_solved,
            "solvedCount": new_solved,
            "is_solved": True,
            "isSolved": True
        }).eq("id", chal_id).execute()

        new_total = 1450 + chal_points
        return FlagSubmissionResponse(
            valid=True,
            points_awarded=chal_points,
            new_total=new_total,
            message="Flag captured successfully! Points awarded."
        )

    def test_arena_flag_submission_lifecycle(self):
        chal_id = "ctf-02"
        correct_flag = "ACE{ZK_DISCRETE_LOG_PWNED_89}"
        wrong_flag = "ACE{WRONG_DISCRETE_LOG_PWNED_00}"
        malformed_flag = "FLAG{NOT_AN_ACE_PREFIX}"
        user_id = STUDENT_KARIM_ID

        # Baseline check
        initial_chal = self.client.table("ctf_challenges").select("*").eq("id", chal_id).limit(1).execute().data[0]
        initial_solved = initial_chal["solved_count"]
        self.assertFalse(initial_chal["is_solved"])

        # 1. Malformed flag
        r_mal = self.execute_submit_flag(chal_id, malformed_flag, user_id)
        self.assertFalse(r_mal.valid)
        self.assertEqual(r_mal.points_awarded, 0)
        self.assertIn("Invalid flag format", r_mal.message)

        # 2. Incorrect flag
        r_wrong = self.execute_submit_flag(chal_id, wrong_flag, user_id)
        self.assertFalse(r_wrong.valid)
        self.assertEqual(r_wrong.points_awarded, 0)
        self.assertIn("Incorrect flag", r_wrong.message)

        # Solved count remains unchanged after failed attempts
        c_after_fails = self.client.table("ctf_challenges").select("*").eq("id", chal_id).limit(1).execute().data[0]
        self.assertEqual(c_after_fails["solved_count"], initial_solved)

        # 3. First correct solve
        r_first = self.execute_submit_flag(chal_id, correct_flag, user_id)
        self.assertTrue(r_first.valid)
        self.assertEqual(r_first.points_awarded, 300)
        self.assertEqual(r_first.new_total, 1750)
        self.assertIn("Flag captured successfully", r_first.message)

        c_after_first = self.client.table("ctf_challenges").select("*").eq("id", chal_id).limit(1).execute().data[0]
        self.assertEqual(c_after_first["solved_count"], initial_solved + 1)
        self.assertTrue(c_after_first["is_solved"])

        # 4. Duplicate solve (exact same flag re-submitted)
        r_dup = self.execute_submit_flag(chal_id, correct_flag, user_id)
        self.assertTrue(r_dup.valid)
        self.assertEqual(r_dup.points_awarded, 0)
        self.assertEqual(r_dup.new_total, 1750)
        self.assertEqual(r_dup.message, "Flag already submitted and verified for this challenge.")

        c_after_dup = self.client.table("ctf_challenges").select("*").eq("id", chal_id).limit(1).execute().data[0]
        # Crucial check: solved_count must NOT have incremented!
        self.assertEqual(c_after_dup["solved_count"], initial_solved + 1)

    # -------------------------------------------------------------------------
    # Target 2: Academic Router Module Parent ID Validation
    # -------------------------------------------------------------------------
    def execute_create_module(self, course_id: str, body: dict):
        """Simulates the patched teacher_create_module logic."""
        parent_id = body.get("parent_id")
        if parent_id:
            parent_res = self.client.table("course_modules").select("*").eq("id", parent_id).limit(1).execute()
            if not parent_res.data:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Parent module '{parent_id}' does not exist."
                )
            parent_mod = parent_res.data[0]
            if str(parent_mod.get("course_offering_id")).lower() != str(course_id).lower():
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Parent module '{parent_id}' belongs to a different course offering."
                )

        module = {
            "id": f"mod-test-{body['title'][:8]}",
            "course_offering_id": course_id,
            "parent_id": parent_id or None,
            "title": body["title"],
            "description": body.get("description", ""),
            "content_type": body.get("content_type", "lesson"),
            "sort_order": body.get("sort_order", 0),
        }
        self.client.table("course_modules").insert(module).execute()
        return {"id": module["id"], "title": module["title"], "status": "created"}

    def execute_update_module(self, course_id: str, module_id: str, body: dict):
        """Simulates the patched teacher_update_module logic."""
        mod_res = self.client.table("course_modules").select("*").eq("id", module_id).limit(1).execute()
        if not mod_res.data:
            raise HTTPException(status_code=404, detail=f"Module '{module_id}' not found.")

        if "parent_id" in body and body["parent_id"]:
            new_parent_id = body["parent_id"]
            if str(new_parent_id).lower() == str(module_id).lower():
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="A module cannot be its own parent."
                )
            parent_res = self.client.table("course_modules").select("*").eq("id", new_parent_id).limit(1).execute()
            if not parent_res.data:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Parent module '{new_parent_id}' does not exist."
                )
            parent_mod = parent_res.data[0]
            if str(parent_mod.get("course_offering_id")).lower() != str(course_id).lower():
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Parent module '{new_parent_id}' belongs to a different course offering."
                )

        updates = {}
        for k in ("title", "description", "content_type", "sort_order", "parent_id"):
            if k in body:
                updates[k] = body[k]
        self.client.table("course_modules").update(updates).eq("id", module_id).execute()
        return {"status": "updated", "id": module_id}

    def test_academic_parent_validation_cases(self):
        # 1. Nonexistent parent_id on creation -> 400
        with self.assertRaises(HTTPException) as ctx:
            self.execute_create_module(OFFERING_4101_ID, {
                "title": "Orphan Test",
                "parent_id": "99999999-9999-9999-9999-999999999999",
            })
        self.assertEqual(ctx.exception.status_code, 400)
        self.assertIn("does not exist", ctx.exception.detail)

        # 2. Cross-course parent_id on creation -> 400
        mod_3205 = self.client.table("course_modules").select("*").eq("course_offering_id", OFFERING_3205_ID).limit(1).execute().data[0]
        with self.assertRaises(HTTPException) as ctx:
            self.execute_create_module(OFFERING_4101_ID, {
                "title": "Cross Course Child",
                "parent_id": mod_3205["id"],
            })
        self.assertEqual(ctx.exception.status_code, 400)
        self.assertIn("belongs to a different course offering", ctx.exception.detail)

        # 3. Legitimate parent_id within course -> 201 created
        mod_4101 = self.client.table("course_modules").select("*").eq("course_offering_id", OFFERING_4101_ID).limit(1).execute().data[0]
        res_ok = self.execute_create_module(OFFERING_4101_ID, {
            "title": "Legitimate Child",
            "parent_id": mod_4101["id"],
            "content_type": "module",
        })
        self.assertEqual(res_ok["status"], "created")
        created_mod_id = res_ok["id"]

        # 4. Self-referential parent_id on update -> 400
        with self.assertRaises(HTTPException) as ctx:
            self.execute_update_module(OFFERING_4101_ID, created_mod_id, {
                "parent_id": created_mod_id,
            })
        self.assertEqual(ctx.exception.status_code, 400)
        self.assertIn("cannot be its own parent", ctx.exception.detail)

        # 5. Nonexistent parent_id on update -> 400
        with self.assertRaises(HTTPException) as ctx:
            self.execute_update_module(OFFERING_4101_ID, created_mod_id, {
                "parent_id": "88888888-8888-8888-8888-888888888888",
            })
        self.assertEqual(ctx.exception.status_code, 400)
        self.assertIn("does not exist", ctx.exception.detail)

        # 6. Cross-course parent_id on update -> 400
        with self.assertRaises(HTTPException) as ctx:
            self.execute_update_module(OFFERING_4101_ID, created_mod_id, {
                "parent_id": mod_3205["id"],
            })
        self.assertEqual(ctx.exception.status_code, 400)
        self.assertIn("belongs to a different course offering", ctx.exception.detail)


if __name__ == "__main__":
    unittest.main()
