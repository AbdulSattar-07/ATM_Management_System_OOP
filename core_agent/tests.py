import json
from unittest.mock import MagicMock, patch
from django.test import TestCase, Client
from django.urls import reverse

class AgentAPITest(TestCase):
    def setUp(self):
        self.client = Client()
        self.url = reverse('generate_code')

    @patch('core_agent.views.agent_app.invoke')
    def test_generate_code_api(self, mock_invoke):
        # Mocking the graph's invoke method
        mock_invoke.return_value = {
            "generated_code": {
                "php": "<?php // PHP code ?>",
                "html": "<form></form>",
                "css": "body { }",
                "js": "console.log('test');",
                "sql": "CREATE TABLE students (...);"
            },
            "compliance_passed": True,
            "validation_feedback": "All good",
            "iteration_count": 1
        }

        data = {"prompt": "I need a student registration form."}
        response = self.client.post(self.url, data=json.dumps(data), content_type='application/json')

        self.assertEqual(response.status_code, 200)
        result = response.json()
        self.assertEqual(result['status'], 'success')
        self.assertIn('generated_code', result)
        self.assertTrue(result['compliance_status'])
        print("Django API integration test passed!")
