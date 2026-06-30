from django.shortcuts import render
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from .masker import process_document


def home(request):
    return render(request, 'core/home.html')


@csrf_exempt
def upload(request):
    if request.method != 'POST':
        return JsonResponse({'error': 'POST only'}, status=405)

    file = request.FILES.get('document')
    if not file:
        return JsonResponse({'error': 'No file uploaded.'}, status=400)

    if file.size > 10 * 1024 * 1024:
        return JsonResponse({'error': 'File too large. Max 10MB.'}, status=400)

    try:
        result = process_document(file)
        return JsonResponse({
            'success': True,
            'explanation': result['explanation'],
            'masked_text': result['masked_text'],
            'masked_items': result['masked_items'],
        })
    except ValueError as e:
        return JsonResponse({'error': str(e)}, status=400)
    except Exception as e:
        return JsonResponse({'error': f'Something went wrong: {str(e)}'}, status=500)
