"""
Empirical verification test for Explorer M1-Fix-2 proposed remediations.
Tests:
1. Arena flag submission duplicate detection (idempotency)
2. Academic module parent_id existence and course_offering_id matching validation
"""

import sys
import os
import unittest
from unittest.mock import MagicMock, patch

# Add api-gateway src to sys.path
GATEWAY_SRC = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", "src", "api-gateway", "src"))
if GATEWAY_SRC not in sys.path:
    sys.path.insert(0, GATEWAY_SRC)

from infrastructure.local_supabase_client import LocalSupabaseClient, OFFERING_4101_ID, OFFERING_3205_ID
from presentation.arena_router import FlagSubmissionResponse, FLAG_REGEX
from fastapi import HTTPException, status
import tempfile
import shutil

class TestRemediationLogic(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.mkdtemp(prefix="test_remediation_")
        self.db_path = os.path.join(self.temp_dir, "test.db")
        self.client = LocalSupabaseClient(self.db_path)

    def tearDown(self):
        self.client.get_connection().close()
        shutil.rmtree(self.temp_dir, ignore_errors=True)

    # -------------------------------------------------------------
    # 1. Arena Submit Flag Duplicate Detection Logic Test
    # -------------------------------------------------------------
    def simulate_submit_flag(self, chal_id: str, flag: str, user_id: str):
        # 1. Fetch challenge
        res = self.client.table("ctf_challenges").select("*").eq("id", chal_id).limit(1).execute()
        if not res.data:
            raise HTTPException(status_code=404, detail="Challenge not found")
        chal = res.data[0]

        submitted_flag = flag.strip()
        if not FLAG_REGEX.match(submitted_flag):
            return {
                "valid": False,
                "points_awarded": 0,
                "new_total": 1450,
                "message": "Invalid flag format. Flags must follow the ACE{...} pattern (e.g. ACE{YOUR_FLAG_HERE})."
            }

        expected_flag = chal.get("flag", "").strip()
        is_correct = (submitted_flag == expected_flag)

        if not is_correct:
            # Audit failed attempt
            self.client.table("ctf_submissions").insert({
                "id": "sub-audit-fail",
                "challenge_id": chal_id,
                "user_id": user_id,
                "submitted_flag": submitted_flag,
                "is_valid": False,
                "points_awarded": 0,
            }).execute()
            return {
                "valid": False,
                "points_awarded": 0,
                "new_total": 1450,
                "message": "Incorrect flag. Payload rejected."
            }

        # Check duplicate solve
        has_user_prior_solve = False
        if user_id:
            prior_subs = self.client.table("ctf_submissions").select("id").eq("challenge_id", chal_id).eq("user_id", user_id).eq("is_valid", True).execute()
            if prior_subs.data:
                has_user_prior_solve = True

        is_already_solved = bool(chal.get("is_solved") or chal.get("isSolved") or has_user_prior_solve)
        chal_points = int(chal.get("points", 100))

        if is_already_solved:
            # Audit duplicate solve with 0 points
            self.client.table("ctf_submissions").insert({
                "id": "sub-audit-dup",
                "challenge_id": chal_id,
                "user_id": user_id,
                "submitted_flag": submitted_flag,
                "is_valid": True,
                "points_awarded": 0,
            }).execute()

            return {
                "valid": True,
                "points_awarded": 0,
                "new_total": 1450 + chal_points,
                "message": "Flag already submitted and verified for this challenge."
            }

        # First-time solve
        self.client.table("ctf_submissions").insert({
            "id": "sub-audit-first",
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

        return {
            "valid": True,
            "points_awarded": chal_points,
            "new_total": 1450 + chal_points,
            "message": "Flag captured successfully! Points awarded."
        }

    def test_arena_flag_idempotency(self):
        chal_id = "ctf-02"
        correct_flag = "ACE{ZK_DISCRETE_LOG_PWNED_89}"
        user_id = "33333333-3333-3333-3333-333333333333"

        # Check initial solved_count
        chal_pre = self.client.table("ctf_challenges").select("*").eq("id", chal_id).limit(1).execute().data[0]
        initial_count = chal_pre["solved_count"]

        # 1. First solve
        res1 = self.simulate_submit_flag(chal_id, correct_flag, user_id)
        self.assertTrue(res1["valid"])
        self.assertEqual(res1["points_awarded"], 300)
        self.assertEqual(res1["new_total"], 1750)
        self.assertIn("Flag captured successfully", res1["message"])

        chal_mid = self.client.table("ctf_challenges").select("*").eq("id", chal_id).limit(1).execute().data[0]
        self.assertEqual(chal_mid["solved_count"], initial_count + 1)
        self.assertTrue(chal_mid["is_solved"])

        # 2. Duplicate solve
        res2 = self.simulate_submit_flag(chal_id, correct_flag, user_id)
        self.assertTrue(res2["valid"])
        self.assertEqual(res2["points_awarded"], 0)
        self.assertEqual(res2["new_total"], 1750)
        self.assertEqual(res2["message"], "Flag already submitted and verified for this challenge.")

        chal_post = self.client.table("ctf_challenges").select("*").eq("id", chal_id).limit(1).execute().data[0]
        # solved_count MUST NOT increment on duplicate!
        self.assertEqual(chal_post["solved_count"], initial_count + 1)

    # -------------------------------------------------------------
    # 2. Academic Module Parent ID Validation Logic Test
    # -------------------------------------------------------------
    def simulate_create_module(self, course_id: str, body: dict):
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
            "id": "new-module-id",
            "course_offering_id": course_id,
            "parent_id": parent_id or None,
            "title": body["title"],
            "description": body.get("description", ""),
            "content_type": body.get("content_type", "lesson"),
            "sort_order": body.get("sort_order", 0),
        }
        self.client.table("course_modules").insert(module).execute()
        return {"id": module["id"], "title": module["title"], "status": "created"}

    def test_academic_parent_validation(self):
        # 1. Non-existent parent_id should raise HTTP 400
        with self.assertRaises(HTTPException) as ctx:
            self.simulate_create_module(OFFERING_4101_ID, {
                "title": "Orphan Child",
                "parent_id": "99999999-9999-9999-9999-999999999999",
            })
        self.assertEqual(ctx.exception.status_code, 400)
        self.assertIn("does not exist", ctx.exception.detail)

        # 2. Cross-course parent_id should raise HTTP 400
        # Find a module from course OFFERING_3205_ID
        mod_3205 = self.client.table("course_modules").select("*").eq("course_offering_id", OFFERING_3205_ID).limit(1).execute().data[0]
        with self.assertRaises(HTTPException) as ctx2:
            self.simulate_create_module(OFFERING_4101_ID, {
                "title": "Cross Course Child",
                "parent_id": mod_3205["id"],
            })
        self.assertEqual(ctx2.exception.status_code, 400)
        self.assertIn("belongs to a different course offering", ctx2.exception.detail)

        # 3. Valid parent_id within same course should succeed
        mod_4101 = self.client.table("course_modules").select("*").eq("course_offering_id", OFFERING_4101_ID).limit(1).execute().data[0]
        res = self.simulate_create_module(OFFERING_4101_ID, {
            "title": "Legitimate Child",
            "parent_id": mod_4101["id"],
        })
        self.assertEqual(res["status"], "created")

        # 4. Root unit with parent_id=None should succeed
        res_root = self.simulate_create_module(OFFERING_4101_ID, {
            "title": "New Unit",
            "parent_id": None,
            "content_type": "unit",
        })
        self.assertEqual(res_root["status"], "created")


if __name__ == "__main__":
    unittest.main()
