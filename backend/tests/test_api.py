import pytest
from fastapi.testclient import TestClient


def test_health_check(client: TestClient):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "healthy"}


def test_create_organization(client: TestClient):
    response = client.post(
        "/api/v1/organizations/",
        json={"name": "Test Org", "domain": "test.com", "plan": "free"},
    )
    assert response.status_code == 200
    data = response.json()
    assert data["name"] == "Test Org"
    assert data["domain"] == "test.com"
    assert data["plan"] == "free"
    assert data["is_active"] is True
    assert "id" in data


def test_get_organizations(client: TestClient):
    client.post(
        "/api/v1/organizations/",
        json={"name": "Org A", "domain": "orga.com", "plan": "free"},
    )
    client.post(
        "/api/v1/organizations/",
        json={"name": "Org B", "domain": "orgb.com", "plan": "starter"},
    )
    response = client.get("/api/v1/organizations/")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 2


def test_get_organization_by_id(client: TestClient):
    create_resp = client.post(
        "/api/v1/organizations/",
        json={"name": "My Org", "domain": "myorg.com", "plan": "growth"},
    )
    org_id = create_resp.json()["id"]
    response = client.get(f"/api/v1/organizations/{org_id}")
    assert response.status_code == 200
    assert response.json()["name"] == "My Org"


def test_get_organization_not_found(client: TestClient):
    response = client.get("/api/v1/organizations/9999")
    assert response.status_code == 404


def test_create_control(client: TestClient):
    org_resp = client.post(
        "/api/v1/organizations/",
        json={"name": "Ctrl Org", "domain": "ctrl.com", "plan": "free"},
    )
    org_id = org_resp.json()["id"]

    response = client.post(
        "/api/v1/controls/",
        json={
            "name": "MFA Enforcement",
            "description": "All users must have MFA enabled",
            "category": "access_control",
            "framework": "soc2",
            "control_id": "AC-1",
            "organization_id": org_id,
        },
    )
    assert response.status_code == 200
    data = response.json()
    assert data["name"] == "MFA Enforcement"
    assert data["category"] == "access_control"
    assert data["status"] == "unknown"
    assert data["control_id"] == "AC-1"


def test_get_controls(client: TestClient):
    org_resp = client.post(
        "/api/v1/organizations/",
        json={"name": "List Org", "domain": "list.com", "plan": "free"},
    )
    org_id = org_resp.json()["id"]

    client.post(
        "/api/v1/controls/",
        json={
            "name": "Control A",
            "category": "access_control",
            "framework": "soc2",
            "control_id": "AC-1",
            "organization_id": org_id,
        },
    )
    client.post(
        "/api/v1/controls/",
        json={
            "name": "Control B",
            "category": "change_management",
            "framework": "soc2",
            "control_id": "CM-1",
            "organization_id": org_id,
        },
    )

    response = client.get("/api/v1/controls/")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 2


def test_get_controls_by_category(client: TestClient):
    org_resp = client.post(
        "/api/v1/organizations/",
        json={"name": "Filter Org", "domain": "filter.com", "plan": "free"},
    )
    org_id = org_resp.json()["id"]

    client.post(
        "/api/v1/controls/",
        json={
            "name": "AC Control",
            "category": "access_control",
            "framework": "soc2",
            "control_id": "AC-1",
            "organization_id": org_id,
        },
    )
    client.post(
        "/api/v1/controls/",
        json={
            "name": "CM Control",
            "category": "change_management",
            "framework": "soc2",
            "control_id": "CM-1",
            "organization_id": org_id,
        },
    )

    response = client.get("/api/v1/controls/?category=access_control")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 1
    assert data[0]["category"] == "access_control"


def test_update_control(client: TestClient):
    org_resp = client.post(
        "/api/v1/organizations/",
        json={"name": "Update Org", "domain": "update.com", "plan": "free"},
    )
    org_id = org_resp.json()["id"]

    create_resp = client.post(
        "/api/v1/controls/",
        json={
            "name": "Original",
            "category": "access_control",
            "framework": "soc2",
            "control_id": "AC-1",
            "organization_id": org_id,
        },
    )
    ctrl_id = create_resp.json()["id"]

    response = client.put(
        f"/api/v1/controls/{ctrl_id}",
        json={"name": "Updated", "status": "pass"},
    )
    assert response.status_code == 200
    assert response.json()["name"] == "Updated"
    assert response.json()["status"] == "pass"


def test_delete_control(client: TestClient):
    org_resp = client.post(
        "/api/v1/organizations/",
        json={"name": "Del Org", "domain": "del.com", "plan": "free"},
    )
    org_id = org_resp.json()["id"]

    create_resp = client.post(
        "/api/v1/controls/",
        json={
            "name": "To Delete",
            "category": "access_control",
            "framework": "soc2",
            "control_id": "AC-1",
            "organization_id": org_id,
        },
    )
    ctrl_id = create_resp.json()["id"]

    response = client.delete(f"/api/v1/controls/{ctrl_id}")
    assert response.status_code == 200

    get_resp = client.get(f"/api/v1/controls/{ctrl_id}")
    assert get_resp.status_code == 404


def test_create_evidence(client: TestClient):
    org_resp = client.post(
        "/api/v1/organizations/",
        json={"name": "Ev Org", "domain": "ev.com", "plan": "free"},
    )
    org_id = org_resp.json()["id"]

    ctrl_resp = client.post(
        "/api/v1/controls/",
        json={
            "name": "Test Control",
            "category": "access_control",
            "framework": "soc2",
            "control_id": "AC-1",
            "organization_id": org_id,
        },
    )
    ctrl_id = ctrl_resp.json()["id"]

    response = client.post(
        "/api/v1/evidence/",
        json={
            "title": "MFA Check",
            "evidence_type": "api_response",
            "is_compliant": True,
            "compliance_score": 100,
            "control_id": ctrl_id,
            "organization_id": org_id,
            "raw_data": {"users_with_mfa": 10, "total_users": 10},
        },
    )
    assert response.status_code == 200
    data = response.json()
    assert data["title"] == "MFA Check"
    assert data["is_compliant"] is True
    assert data["compliance_score"] == 100


def test_get_evidence_by_control(client: TestClient):
    org_resp = client.post(
        "/api/v1/organizations/",
        json={"name": "EvFilter Org", "domain": "evfilter.com", "plan": "free"},
    )
    org_id = org_resp.json()["id"]

    ctrl_resp = client.post(
        "/api/v1/controls/",
        json={
            "name": "Filter Control",
            "category": "access_control",
            "framework": "soc2",
            "control_id": "AC-1",
            "organization_id": org_id,
        },
    )
    ctrl_id = ctrl_resp.json()["id"]

    client.post(
        "/api/v1/evidence/",
        json={
            "title": "Evidence 1",
            "evidence_type": "api_response",
            "control_id": ctrl_id,
            "organization_id": org_id,
        },
    )
    client.post(
        "/api/v1/evidence/",
        json={
            "title": "Evidence 2",
            "evidence_type": "api_response",
            "control_id": ctrl_id,
            "organization_id": org_id,
        },
    )

    response = client.get(f"/api/v1/evidence/?control_id={ctrl_id}")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 2


def test_create_report(client: TestClient):
    org_resp = client.post(
        "/api/v1/organizations/",
        json={"name": "Report Org", "domain": "report.com", "plan": "starter"},
    )
    org_id = org_resp.json()["id"]

    response = client.post(
        "/api/v1/reports/",
        json={
            "title": "SOC 2 Q4 Report",
            "framework": "soc2",
            "report_type": "comprehensive",
            "organization_id": org_id,
        },
    )
    assert response.status_code == 200
    data = response.json()
    assert data["title"] == "SOC 2 Q4 Report"
    assert data["framework"] == "soc2"
    assert data["status"] == "generating"


def test_create_integration(client: TestClient):
    org_resp = client.post(
        "/api/v1/organizations/",
        json={"name": "Int Org", "domain": "int.com", "plan": "free"},
    )
    org_id = org_resp.json()["id"]

    response = client.post(
        "/api/v1/integrations/",
        json={
            "name": "github",
            "display_name": "GitHub",
            "organization_id": org_id,
        },
    )
    assert response.status_code == 200
    data = response.json()
    assert data["name"] == "github"
    assert data["display_name"] == "GitHub"
    assert data["sync_status"] == "pending"


def test_sync_integration(client: TestClient):
    org_resp = client.post(
        "/api/v1/organizations/",
        json={"name": "Sync Org", "domain": "sync.com", "plan": "free"},
    )
    org_id = org_resp.json()["id"]

    int_resp = client.post(
        "/api/v1/integrations/",
        json={
            "name": "github",
            "display_name": "GitHub",
            "organization_id": org_id,
        },
    )
    int_id = int_resp.json()["id"]

    response = client.post(f"/api/v1/integrations/{int_id}/sync")
    assert response.status_code == 200
    assert response.json()["message"] == "Sync started"
