import re
from agents.platform_classifier_agent import PlatformClassifierAgent

COMMON_FEATURES = {
    'auth': ['login', 'signup', 'authentication', 'user login', 'register'],
    'dashboard': ['dashboard', 'analytics', 'summary'],
    'task crud': ['task', 'todo', 'create task', 'update task'],
    'appointment booking': ['appointment', 'booking', 'doctor', 'schedule'],
    'expense tracking': ['expense', 'category', 'report', 'csv export'],
    'inventory management': ['inventory', 'stock', 'warehouse', 'sku'],
    'order management': ['order', 'checkout', 'cart', 'invoice'],
    'batch processing': ['batch', 'vsam', 'sequential file'],
    'online transaction': ['cics', 'online', 'screen', 'transaction'],
    'deployment': ['deploy', 'kubernetes', 'terraform', 'pipeline', 'aws', 'ec2'],
}

ROLE_HINTS = {
    'admin': ['admin', 'administrator'],
    'customer': ['customer', 'buyer'],
    'doctor': ['doctor'],
    'patient': ['patient'],
    'employee': ['employee', 'staff'],
    'manager': ['manager'],
    'user': ['user', 'member'],
}

ENTITY_HINTS = {
    'task': ['task', 'todo'],
    'appointment': ['appointment', 'booking'],
    'doctor': ['doctor'],
    'patient': ['patient'],
    'expense': ['expense'],
    'category': ['category'],
    'report': ['report'],
    'inventory_item': ['inventory', 'stock', 'sku', 'item'],
    'order': ['order', 'invoice'],
    'customer_record': ['customer', 'vsam'],
    'audit_table': ['db2', 'audit'],
    'ec2_instance': ['ec2'],
    'vpc': ['vpc', 'subnet'],
    'product': ['product', 'catalog'],
    'payroll_record': ['payroll'],
}

class GoalInterpreterAgent:
    def __init__(self, llm):
        self.llm = llm
        self.classifier = PlatformClassifierAgent()

    def _extract_roles(self, text: str) -> list[str]:
        roles = []
        for role, hints in ROLE_HINTS.items():
            if any(h in text for h in hints):
                roles.append(role)
        return roles or ['user', 'admin']

    def _extract_entities(self, text: str) -> list[str]:
        entities = []
        for entity, hints in ENTITY_HINTS.items():
            if any(h in text for h in hints):
                entities.append(entity)
        return entities or ['user']

    def _extract_features(self, text: str) -> list[str]:
        features = []
        for feature, hints in COMMON_FEATURES.items():
            if any(h in text for h in hints):
                features.append(feature)
        if 'auth' not in features and any(k in text for k in ['saas', 'login', 'user']):
            features.append('auth')
        return features or ['auth', 'dashboard']

    def _guess_product_name(self, text: str) -> str:
        text = text.strip()
        m = re.search(r'build\s+(?:a|an)?\s*(.+)', text, re.IGNORECASE)
        candidate = m.group(1) if m else text
        candidate = candidate.split('\n')[0].strip().rstrip('.')
        return candidate[:80] if candidate else 'generated application'

    def run(self, goal_text: str) -> dict:
        text = (goal_text or '').lower()
        classification = self.classifier.classify(goal_text)
        backend = 'terraform' if classification['platform'] == 'cloud' else ('cobol' if classification['platform'] == 'mainframe' else ('java' if 'java' in classification['languages'] else 'fastapi'))
        database = 'db2' if 'sql' in classification['languages'] or 'db2' in text else ('aws' if classification['platform'] == 'cloud' else 'sqlite')
        type_name = 'cloud_iac' if classification['platform'] == 'cloud' else ('mainframe' if classification['platform'] == 'mainframe' else ('saas' if 'saas' in text or 'dashboard' in text else 'web_app'))

        return {
            'product_name': self._guess_product_name(goal_text),
            'product': self._guess_product_name(goal_text),
            'type': type_name,
            'backend': backend,
            'database': database,
            'roles': self._extract_roles(text),
            'entities': self._extract_entities(text),
            'features': self._extract_features(text),
            'platform': classification['platform'],
            'languages': classification['languages'],
            'artifacts_required': classification['artifacts_required'],
            'classifier_summary': classification,
        }
