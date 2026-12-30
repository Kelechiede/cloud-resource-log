from database import SessionLocal, engine
import models
import auth

# Public demo account. These are fake credentials for a demo with simulated data.
DEMO_USERNAME = "demo"
DEMO_EMAIL = "demo@example.com"
DEMO_PASSWORD = "DemoPass123!"


def seed_if_empty():
    """Create the demo admin and sample instances if the tables are empty."""
    models.Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        if db.query(models.Admin).count() == 0:
            db.add(models.Admin(
                username=DEMO_USERNAME,
                email=DEMO_EMAIL,
                password=auth.hash_password(DEMO_PASSWORD),
            ))
            db.commit()
        if db.query(models.Instance).count() == 0:
            instances = [
            models.Instance(
                name="web-server-01",
                type="t2.medium",
                region="ca-central-1",
                cpu=2.0,
                ram_gb=4.0,
                cost_per_hr=0.052,
                status="running",
                uptime_hrs=720.0
            ),
            models.Instance(
                name="db-server-01",
                type="t3.large",
                region="ca-central-1",
                cpu=4.0,
                ram_gb=8.0,
                cost_per_hr=0.094,
                status="running",
                uptime_hrs=720.0
            ),
            models.Instance(
                name="ml-training-01",
                type="p3.2xlarge",
                region="us-east-1",
                cpu=8.0,
                ram_gb=61.0,
                cost_per_hr=3.823,
                status="stopped",
                uptime_hrs=48.0
            ),
            models.Instance(
                name="api-server-01",
                type="t2.small",
                region="ca-central-1",
                cpu=1.0,
                ram_gb=2.0,
                cost_per_hr=0.026,
                status="running",
                uptime_hrs=720.0
            ),
            models.Instance(
                name="cache-server-01",
                type="r5.large",
                region="us-east-1",
                cpu=2.0,
                ram_gb=16.0,
                cost_per_hr=0.151,
                status="running",
                uptime_hrs=360.0
            ),
            models.Instance(
                name="batch-worker-01",
                type="c5.xlarge",
                region="eu-west-1",
                cpu=4.0,
                ram_gb=8.0,
                cost_per_hr=0.192,
                status="terminated",
                uptime_hrs=96.0
            ),
            models.Instance(
                name="analytics-01",
                type="r5.xlarge",
                region="ca-central-1",
                cpu=4.0,
                ram_gb=32.0,
                cost_per_hr=0.302,
                status="running",
                uptime_hrs=504.0
            ),
            models.Instance(
                name="backup-server-01",
                type="t2.micro",
                region="ca-central-1",
                cpu=1.0,
                ram_gb=1.0,
                cost_per_hr=0.013,
                status="running",
                uptime_hrs=720.0
            ),
            ]
            db.add_all(instances)
            db.commit()
    finally:
        db.close()


if __name__ == "__main__":
    seed_if_empty()
    print("Database seeded (only fills empty tables).")
