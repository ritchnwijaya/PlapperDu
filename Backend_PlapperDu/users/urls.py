from django.urls import include, path
from users.views import RegisterView, LoginView, LogoutView, MeView,VerifyEmailView, ResendActivationView, ChangePasswordView

urlpatterns = [
    path('password-reset/', include('django_rest_passwordreset.urls', namespace='password_reset')),
    path('signup/', RegisterView.as_view(), name='api_signup'),
    path('login/', LoginView.as_view(), name='login'),
    path('verify-email/', VerifyEmailView.as_view(), name='verify-email'),
    path('resend-activation/', ResendActivationView.as_view(), name='resend-activation'),
    path('me/', MeView.as_view(), name='api_me'),
    path('logout/', LogoutView.as_view(), name='api_logout'),
    path('change-password/', ChangePasswordView.as_view(), name='change-password'),

]

