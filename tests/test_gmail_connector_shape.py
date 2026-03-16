from integrations.connectors.gmail_connector import GmailConnector

def test_gmail_connector_returns_shape():
    result = GmailConnector().fetch_messages()
    assert "mode" in result
    assert "status" in result
    assert "messages" in result
