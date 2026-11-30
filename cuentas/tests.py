from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse


class PruebasCuentas(TestCase):
    @classmethod
    def setUpTestData(cls):
        get_user_model().objects.create_user(
            username="usuarioprueba",
            password="Clave-segura-2026",
        )

    def test_iniciar_sesion(self):
        respuesta = self.client.post(
            reverse("login"),
            {"username": "usuarioprueba", "password": "Clave-segura-2026"},
        )
        self.assertRedirects(respuesta, reverse("inicio"))
        respuesta = self.client.get(reverse("inicio"))
        self.assertContains(respuesta, "Hola, usuarioprueba")

    def test_cerrar_sesion(self):
        self.client.login(username="usuarioprueba", password="Clave-segura-2026")
        respuesta = self.client.post(reverse("logout"))
        self.assertRedirects(respuesta, reverse("inicio"))
        respuesta = self.client.get(reverse("inicio"))
        self.assertContains(respuesta, "Iniciar sesión")

    def test_registro_con_inicio_sesion_automatico(self):
        respuesta = self.client.post(
            reverse("registro"),
            {
                "username": "nuevousuario",
                "password1": "Clave-segura-2026",
                "password2": "Clave-segura-2026",
            },
        )
        self.assertRedirects(respuesta, reverse("inicio"))
        self.assertTrue(
            get_user_model().objects.filter(username="nuevousuario").exists()
        )
        inicio = self.client.get(reverse("inicio"))
        self.assertContains(inicio, "Hola, nuevousuario")
