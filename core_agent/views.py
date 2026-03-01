import json
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from core_agent.graph import app as agent_app

@csrf_exempt
def generate_code_view(request):
    """
    Django view that handles requests to generate ERP-standardized code.
    """
    if request.method != 'POST':
        return JsonResponse({"error": "Only POST requests are allowed."}, status=405)

    try:
        data = json.loads(request.body)
        user_request = data.get("prompt")

        if not user_request:
            return JsonResponse({"error": "Prompt is required."}, status=400)

        # Initialize state
        initial_state = {
            "user_request": user_request,
            "intent": None,
            "relevant_rules": [],
            "generated_code": None,
            "validation_feedback": None,
            "iteration_count": 0,
            "compliance_passed": False
        }

        # Run the agent workflow
        final_state = agent_app.invoke(initial_state)

        return JsonResponse({
            "status": "success",
            "generated_code": final_state["generated_code"],
            "compliance_status": final_state["compliance_passed"],
            "feedback": final_state["validation_feedback"],
            "iterations": final_state["iteration_count"]
        })

    except Exception as e:
        return JsonResponse({"error": str(e)}, status=500)
