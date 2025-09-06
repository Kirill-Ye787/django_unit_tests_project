from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.http import JsonResponse, Http404
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse_lazy
from django.views.generic import ListView, DetailView, CreateView, UpdateView, RedirectView

from .models import Post
from .forms import PostForm

class PostListView(ListView):
    model = Post
    context_object_name = 'posts'
    template_name = 'posts/post_list.html'

class PostDetailView(DetailView):
    model = Post
    context_object_name = 'post'
    template_name = 'posts/post_detail.html'

class AuthorRequiredMixin(UserPassesTestMixin):
    def test_func(self):
        obj = self.get_object()
        return self.request.user.is_authenticated and (obj.author_id == self.request.user.id)

    def handle_no_permission(self):
        if self.request.user.is_authenticated:
            raise Http404("Not found")
        return super().handle_no_permission()

class PostCreateView(LoginRequiredMixin, CreateView):
    model = Post
    form_class = PostForm
    template_name = 'posts/post_form.html'

    def form_valid(self, form):
        post = form.save(commit=False)
        post.author = self.request.user if self.request.user.is_authenticated else None
        post.save()
        return redirect('posts:detail', pk=post.pk)

class PostUpdateView(AuthorRequiredMixin, UpdateView):
    model = Post
    form_class = PostForm
    template_name = 'posts/post_form.html'

    def get_success_url(self):
        return reverse_lazy('posts:detail', kwargs={'pk': self.object.pk})

def api_posts_list(request):
    data = list(Post.objects.values('id', 'title', 'body'))
    return JsonResponse(data, safe=False)

class RootRedirectView(RedirectView):
    pattern_name = 'posts:list'
