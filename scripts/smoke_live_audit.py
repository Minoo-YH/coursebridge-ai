from backend import close_persistence, create_app


def main() -> None:
    app = create_app(
        {
            "PERSISTENCE_ENABLED": True,
        }
    )

    payload = {
        "ects": 5,
        "hours": [36, 48, 40, 37],
        "sources": {
            "outcomes": (
                "Students will understand object-oriented "
                "programming, inheritance and polymorphism."
            ),
            "materials": (
                "Week 1: Python variables. "
                "Week 2: Conditional statements. "
                "Week 3: Loops and functions."
            ),
            "exam": (
                "The exam chapters will be announced later. "
                "The exam format has not been confirmed."
            ),
        },
    }

    try:
        client = app.test_client()

        print("Running live curriculum audit...")

        response = client.post("/api/audit", json=payload)
        data = response.get_json()

        print("HTTP Status:", response.status_code)
        print("AI Mode:", data.get("mode"))
        print("Expected Hours:", data.get("budget"))
        print("Actual Hours:", data.get("total"))
        print("Difference:", data.get("difference"))
        print("AI Findings:", len(data.get("findings", [])))
        print("Persistence:", data.get("persistence_status"))
        print("Audit ID:", data.get("audit_id"))

        assert response.status_code == 200
        assert data["mode"] == "live-ai"
        assert data["persistence_status"] == "saved"

        repository = app.config["AUDIT_REPOSITORY"]
        record = repository.get_by_id(data["audit_id"])

        assert record is not None
        assert record.audit_id == data["audit_id"]
        assert record.workload.expected_hours == 135
        assert record.workload.actual_hours == 161
        assert record.mode == "live-ai"

        assert [finding.model_dump() for finding in record.findings] == data["findings"]

        print("\nMongoDB record verified successfully.")
        print("Created At:", record.created_at.isoformat())
        print("Stored Findings:", len(record.findings))

        for finding in record.findings:
            print("\nCategory:", finding.category)
            print("Summary:", finding.summary)
            print("Evidence:", finding.quote)
            print("Recommendation:", finding.action)

        print("\nLIVE END-TO-END SMOKE TEST PASSED")

    finally:
        close_persistence(app)


if __name__ == "__main__":
    main()
