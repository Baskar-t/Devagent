import requests
from app.core.config import SLACK_WEBHOOK_URL, SLACK_ENABLE_LIVE

class SlackConnector:
    def build_status_message(self, project_name: str, result_json: dict) -> dict:
        metrics = result_json.get("engineering_metrics", {}) or {}
        tests = result_json.get("test_results", {}) or {}
        real_tests = result_json.get("real_test_execution", {}) or {}
        message = (
            f"DevAgent update for {project_name}: "
            f"quality_score={metrics.get('quality_score')}, "
            f"sim_tests={tests.get('passed_count')}, "
            f"real_tests={real_tests.get('status')}, "
            f"impact={result_json.get('impact_analysis', {}).get('impact_level')}, "
            f"risk={result_json.get('decision_analysis', {}).get('risk', {}).get('risk_level')}"
        )
        return {"channel": "#devagent-updates", "message": message}

    def execute_or_prepare(self, project_name: str, result_json: dict) -> dict:
        payload = self.build_status_message(project_name, result_json)
        if not SLACK_ENABLE_LIVE or not SLACK_WEBHOOK_URL:
            return {**payload, "mode": "dry_run", "status": "not_sent"}

        try:
            resp = requests.post(
                SLACK_WEBHOOK_URL,
                json={"text": payload["message"]},
                timeout=30,
            )
            if 200 <= resp.status_code < 300:
                return {**payload, "mode": "live", "status": "sent", "http_status": resp.status_code}
            return {
                **payload,
                "mode": "live",
                "status": "error",
                "http_status": resp.status_code,
                "response_text": resp.text,
            }
        except Exception as e:
            return {**payload, "mode": "live", "status": "error", "error": str(e)}
