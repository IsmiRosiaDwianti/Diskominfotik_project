from django.views.generic import ListView, CreateView, TemplateView, UpdateView
from django.urls import reverse_lazy
from django.http import JsonResponse
from django.shortcuts import redirect, get_object_or_404
from django.views import View
from django.utils import timezone
from datetime import timedelta

from collections import defaultdict

from .models import Service, Contact, PowerLog, Log


# ======================
# HELPER DASHBOARD
# ======================
def get_dashboard_data():
    services = Service.objects.all()

    total = services.count()
    up = services.filter(last_status='UP').count()
    down = services.filter(last_status='DOWN').count()

    percent = int((up / total) * 100) if total > 0 else 0

    # ======================
    # 🔥 7 HARI DATA REAL (PER HARI)
    # ======================
    today = timezone.now().date()
    seven_days_ago = today - timedelta(days=6)

    logs = Log.objects.filter(timestamp__date__gte=seven_days_ago)

    # grouping per hari
    daily = defaultdict(list)

    for log in logs:
        day = log.timestamp.date()
        daily[day].append(log.status)

    labels = []
    data = []

    # generate 7 hari terakhir (biar selalu lengkap)
    for i in range(7):
        day = seven_days_ago + timedelta(days=i)

        statuses = daily.get(day, [])

        if statuses:
            up_count = statuses.count('UP')
            percent_day = int((up_count / len(statuses)) * 100)
        else:
            percent_day = 100  # asumsi aman kalau tidak ada data

        labels.append(day.strftime("%a"))  # Mon, Tue, dll
        data.append(percent_day)

    return {
        'services': services,
        'total': total,
        'up': up,
        'down': down,
        'percent': percent,

        # 🔥 chart 7 hari
        'labels': labels,
        'data': data,
    }


# ======================
# DASHBOARD
# ======================
class DashboardView(TemplateView):
    template_name = 'services/dashboard.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context.update(get_dashboard_data())
        return context


# ======================
# SERVICE LIST
# ======================
class ServiceListView(ListView):
    model = Service
    template_name = 'services/service_list.html'
    context_object_name = 'services'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context.update(get_dashboard_data())
        return context


# ======================
# CREATE SERVICE
# ======================
class ServiceCreateView(CreateView):
    model = Service
    template_name = 'services/service_form.html'
    fields = ['name', 'url', 'service_type']
    success_url = reverse_lazy('service_list')


# ======================
# UPDATE SERVICE
# ======================
class ServiceUpdateView(UpdateView):
    model = Service
    template_name = 'services/service_form.html'
    fields = ['name', 'url', 'service_type']
    success_url = reverse_lazy('service_list')


# ======================
# DELETE SERVICE
# ======================
class ServiceDeleteView(View):
    def post(self, request, pk):
        service = get_object_or_404(Service, pk=pk)
        service.delete()
        return redirect('service_list')


# ======================
# CONTACT
# ======================
class ContactListView(ListView):
    model = Contact
    template_name = 'services/contact_list.html'
    context_object_name = 'contacts'


class ContactCreateView(CreateView):
    model = Contact
    template_name = 'services/contact_form.html'
    fields = ['name', 'phone_number']
    success_url = reverse_lazy('contact_list')


class ContactUpdateView(UpdateView):
    model = Contact
    template_name = 'services/contact_form.html'
    fields = ['name', 'phone_number']
    success_url = reverse_lazy('contact_list')


class ContactDeleteView(View):
    def post(self, request, pk):
        contact = get_object_or_404(Contact, pk=pk)
        contact.delete()
        return redirect('contact_list')


# ======================
# POWER DASHBOARD
# ======================
class PowerView(TemplateView):
    template_name = 'services/power.html'


# ======================
# API POWER DATA
# ======================
def power_data(request):
    logs = PowerLog.objects.order_by('-timestamp')[:10]

    data = {
        "labels": [log.timestamp.strftime("%H:%M:%S") for log in logs][::-1],
        "voltage": [log.voltage for log in logs][::-1],
        "current": [log.current for log in logs][::-1],
        "power": [log.power for log in logs][::-1],
    }

    return JsonResponse(data)