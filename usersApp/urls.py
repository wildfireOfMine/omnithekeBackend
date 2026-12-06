from django.contrib import admin
from rest_framework_simplejwt.views import TokenObtainPairView
from django.urls import path
from usersApp import views

urlpatterns = [
    path('login/', views.ObtenerToken.as_view()),
    path('registrarse/', views.registrarseView.as_view()),
    path('confirmarCuenta/', views.confirmarCuentaView.as_view()),
    path('solicitarRecuperacion/', views.solicitarRecuperacionView.as_view()),
    path('restablecerContrasena/', views.restablecerContrasenaView.as_view()),

    path('todosDoctores/', views.todosDoctoresView.as_view()),
    path('registrarseDoctor/', views.registrarseDoctorView.as_view()),
    path('getDoctor/<int:pk>/', views.getDoctorView.as_view()),
    path('putDoctor/<int:pk>/', views.putDoctorView.as_view()),
    path('deleteDoctor/<int:pk>/', views.deleteDoctorView.as_view()),
    path('restaurarDoctor/<int:pk>/', views.restaurarDoctorView.as_view()),

    path('especialidades/', views.todasEspecialidadesView.as_view()),
    path('especialidadesList/', views.todasEspecialidadesListView.as_view()),
    path('getEspecialidad/<int:pk>/', views.getEspecialidadView.as_view()),
    path('postEspecialidad/', views.postEspecialidadView.as_view()),
    path('putEspecialidad/<int:pk>/', views.putEspecialidadView.as_view()),
    path('deleteEspecialidad/<int:pk>/', views.deleteEspecialidadView.as_view()),

    path('aseguradoras/', views.todasAseguradorasView.as_view()),
    path('aseguradorasList/', views.todasAseguradorasListView.as_view()),
    path('getAseguradora/<int:pk>/', views.getAseguradoraView.as_view()),
    path('postAseguradora/', views.postAseguradoraView.as_view()),
    path('putAseguradora/<int:pk>/', views.putAseguradoraView.as_view()),
    path('deleteAseguradora/<int:pk>/', views.deleteAseguradoraView.as_view()),

    path('recepcionistasList/', views.todosRecepcionistasListView.as_view()),
    path('registrarseRecepcionista/', views.registrarseRecepcionistaView.as_view()),
    path('getRecepcionista/<int:pk>/', views.getRecepcionistaView.as_view()),
    path('putRecepcionista/<int:pk>/', views.putRecepcionistaView.as_view()),
    path('deleteRecepcionista/<int:pk>/', views.deleteRecepcionistaView.as_view()),
    path('restaurarRecepcionista/<int:pk>/', views.restaurarRecepcionistaView.as_view()),
    path('getPaciente/<str:pk>/', views.getPacienteView.as_view()),
    path('patchPaciente/<int:pk>/', views.patchPacienteView.as_view()),
    path('deletePaciente/<int:pk>/', views.deletePacienteView.as_view()),
    
    path('invitarUsuario/', views.invitarUsuarioView.as_view()),
    path('estadisticas/', views.estadisticasView.as_view()),
]