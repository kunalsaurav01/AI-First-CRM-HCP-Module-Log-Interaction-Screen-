"""
Demo data seeder – populates the DB with sample HCPs and interactions
"""
from app.db.database import SessionLocal
from app.models.db_models import HCP, Interaction, Material, Sample
from datetime import datetime, timedelta
import json


def seed_demo_data():
    db = SessionLocal()
    try:
        # Skip if data already exists
        if db.query(HCP).count() > 0:
            return

        # ── Seed HCPs ──────────────────────────────────────────────────────
        hcps = [
            HCP(name="Dr. Priya Sharma", specialty="Oncologist",
                institution="Apollo Hospitals, Bengaluru", email="p.sharma@apollo.com",
                territory="South India"),
            HCP(name="Dr. Rajesh Kumar", specialty="Cardiologist",
                institution="Fortis Hospital, Mumbai", email="r.kumar@fortis.com",
                territory="West India"),
            HCP(name="Dr. Anita Desai", specialty="Diabetologist",
                institution="AIIMS Delhi", email="a.desai@aiims.edu",
                territory="North India"),
            HCP(name="Dr. Vikram Nair", specialty="Neurologist",
                institution="Manipal Hospital, Bengaluru", email="v.nair@manipal.com",
                territory="South India"),
            HCP(name="Dr. Sunita Reddy", specialty="Pulmonologist",
                institution="Yashoda Hospitals, Hyderabad", email="s.reddy@yashoda.com",
                territory="South India"),
        ]
        db.add_all(hcps)
        db.flush()

        # ── Seed Materials ─────────────────────────────────────────────────
        materials = [
            Material(name="OncoBoost Phase III Study", type="Clinical Study",
                     product="OncoBoost", description="Full Phase III efficacy and safety data"),
            Material(name="CardioShield Product Brochure", type="Brochure",
                     product="CardioShield", description="Product overview and dosing guide"),
            Material(name="GlucoBalance Patient Education", type="Patient Aid",
                     product="GlucoBalance", description="HCP-facing patient education kit"),
        ]
        db.add_all(materials)

        # ── Seed Samples ───────────────────────────────────────────────────
        samples = [
            Sample(product_name="OncoBoost 50mg", lot_number="LOT-2025-OB-001",
                   quantity=10, unit="vials"),
            Sample(product_name="CardioShield 10mg", lot_number="LOT-2025-CS-042",
                   quantity=30, unit="tablets"),
        ]
        db.add_all(samples)
        db.flush()

        # ── Seed Interactions ──────────────────────────────────────────────
        interactions = [
            Interaction(
                hcp_id=hcps[0].id,
                interaction_type="meeting",
                date=datetime.utcnow() - timedelta(days=21),
                attendees=["Sarah (MSL)", "Rep: Arun Mehta"],
                topics_discussed="Discussed OncoBoost Phase III trial results. HCP showed strong interest in the improved progression-free survival data. Reviewed dosing protocol for late-stage NSCLC patients.",
                ai_summary="Dr. Sharma expressed high interest in OncoBoost's Phase III PFS improvements. Key concern: insurance coverage for Tier 3 patients. Agreed to consider prescribing for eligible patients.",
                sentiment="positive",
                outcomes="HCP agreed to trial OncoBoost for 3 eligible patients next month.",
                follow_up_actions="Send full Phase III PDF. Schedule follow-up in 2 weeks.",
                ai_suggested_followups=[
                    "Send OncoBoost Phase III full PDF within 48 hours",
                    "Schedule follow-up meeting in 2 weeks",
                    "Nominate Dr. Sharma for advisory board"
                ],
                materials_shared=[{"name": "OncoBoost Phase III Study", "type": "Clinical Study"}],
                samples_distributed=[{"product": "OncoBoost 50mg", "qty": 5, "unit": "vials"}],
            ),
            Interaction(
                hcp_id=hcps[1].id,
                interaction_type="call",
                date=datetime.utcnow() - timedelta(days=7),
                attendees=["Rep: Meera Joshi"],
                topics_discussed="Brief check-in call. Discussed CardioShield's new once-daily formulation. HCP had questions about drug interactions with ACE inhibitors.",
                ai_summary="Dr. Kumar is cautiously interested in the new CardioShield OD. Asked about ACE inhibitor interactions — requires Medical Affairs response.",
                sentiment="neutral",
                outcomes="Will review drug interaction data before making prescribing decision.",
                follow_up_actions="Send drug interaction profile. Connect with Medical Affairs.",
                ai_suggested_followups=[
                    "Share CardioShield drug interaction profile within 24 hours",
                    "Arrange Medical Science Liaison call",
                    "Follow up in 10 days"
                ],
                materials_shared=[{"name": "CardioShield Product Brochure", "type": "Brochure"}],
                samples_distributed=[],
            ),
        ]
        db.add_all(interactions)
        db.commit()
        print("✅ Demo data seeded: 5 HCPs, 3 materials, 2 samples, 2 interactions")

    except Exception as e:
        db.rollback()
        print(f"⚠️  Seeding error (may be harmless if already seeded): {e}")
    finally:
        db.close()
