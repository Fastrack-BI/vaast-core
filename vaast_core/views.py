from django.contrib.auth.decorators import login_required
from django.http import HttpResponse
from django.shortcuts import render


def grafana_auth_verify(request):
    if request.user.is_authenticated:
        response = HttpResponse(status=200)
        response['X-Auth-User'] = request.user.username
        return response
    return HttpResponse(status=401)


@login_required
def system_status(request):
    from vaast_core.models import IngestorConfiguration
    from vaast_core.registry import ingestor_registry

    configs = IngestorConfiguration.objects.all().order_by('label')
    ingestor_statuses = []

    for config in configs:
        ingestor_class = ingestor_registry.get(config.slug)
        status = None
        if ingestor_class:
            try:
                ingestor = ingestor_class(config.config)
                status = ingestor.get_status()
            except NotImplementedError:
                pass
            except Exception:
                pass
        ingestor_statuses.append({
            'config': config,
            'status': status,
        })

    return render(request, 'vaast_core/status.html', {
        'ingestor_statuses': ingestor_statuses,
    })


@login_required
def shell_home(request):
    return render(request, 'vaast_core/shell.html')
