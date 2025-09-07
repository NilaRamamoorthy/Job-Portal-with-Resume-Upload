from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView, FormView, View
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse_lazy
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.core.mail import send_mail
from .models import Job, Application
from .forms import JobSearchForm, ApplicationForm

class JobListView(ListView):
    model = Job
    paginate_by = 3
    template_name = 'jobs/job_list.html'
    context_object_name = 'jobs'

    def get_queryset(self):
        qs = Job.objects.all().order_by('-created_at')
        q = self.request.GET.get('query')
        if q:
            qs = qs.filter(title__icontains=q) | qs.filter(company__icontains=q)
        return qs

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['form'] = JobSearchForm(self.request.GET)
        return context


class JobDetailView(DetailView):
    model = Job
    template_name = 'jobs/job_detail.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        job = self.get_object()

        context['has_applied'] = False
        if self.request.user.is_authenticated:
            context['has_applied'] = Application.objects.filter(
                job=job,
                applicant=self.request.user,
                status='applied'
            ).exists()
        return context


class JobCreateView(LoginRequiredMixin, CreateView):
    model = Job
    fields = ['title', 'company', 'description']
    template_name = 'jobs/job_form.html'

    def form_valid(self, form):
        form.instance.poster = self.request.user
        return super().form_valid(form)

class JobUpdateView(LoginRequiredMixin, UserPassesTestMixin, UpdateView):
    model = Job
    fields = ['title', 'company', 'description']
    template_name = 'jobs/job_form.html'

    def test_func(self):
        return self.get_object().poster == self.request.user

class JobDeleteView(LoginRequiredMixin, UserPassesTestMixin, DeleteView):
    model = Job
    success_url = reverse_lazy('jobs:job-list')
    template_name = 'jobs/job_confirm_delete.html'

    def test_func(self):
        return self.get_object().poster == self.request.user

class ApplyJobView(LoginRequiredMixin, FormView):
    form_class = ApplicationForm
    template_name = 'jobs/application_form.html'

    def dispatch(self, request, *args, **kwargs):
        self.job = get_object_or_404(Job, pk=self.kwargs['pk'])
        return super().dispatch(request, *args, **kwargs)

    def form_valid(self, form):
        Application.objects.create(
            job=self.job,
            applicant=self.request.user,
            resume=self.request.FILES['resume'],
        )
        send_mail(
            subject=f"Application received for {self.job.title}",
            message=f"Hi {self.request.user.username}, your application is submitted!",
            from_email=None,
            recipient_list=[self.request.user.email],
            fail_silently=True,
        )
        return redirect(self.job.get_absolute_url())
