from app.services.requirement_service import RequirementService

def test_build_goal_text_email():
    text = RequirementService().build_goal_text(
        prompt='', source_type='email', email_subject='Need CRM', email_body='Build customer dashboard'
    )
    assert 'Need CRM' in text and 'Build customer dashboard' in text
