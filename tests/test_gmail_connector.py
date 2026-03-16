from integrations.connectors.gmail_connector import GmailConnector

def test_gmail_connector_dry_run():
    result = GmailConnector().fetch_messages()
    assert "mode" in result
    assert "messages" in result
