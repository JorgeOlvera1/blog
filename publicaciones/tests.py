from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from .models import Publicacion


class PruebasBlog(TestCase):
    @classmethod
    def setUpTestData(cls):
        Usuario = get_user_model()
        cls.usuario = Usuario.objects.create_user(
            username="usuarioprueba",
            email="prueba@ejemplo.mx",
            password="Clave-segura-2026",
        )
        cls.otro_usuario = Usuario.objects.create_user(
            username="otrousuario",
            email="otro@ejemplo.mx",
            password="Clave-segura-2026",
        )
        cls.publicacion = Publicacion.objects.create(
            titulo="Un buen título",
            autor=cls.usuario,
            contenido="Un contenido muy interesante.",
        )

    def test_modelo_publicacion(self):
        self.assertEqual(self.publicacion.titulo, "Un buen título")
        self.assertEqual(self.publicacion.autor.username, "usuarioprueba")
        self.assertEqual(self.publicacion.contenido, "Un contenido muy interesante.")
        self.assertEqual(str(self.publicacion), "Un buen título")
        self.assertEqual(
            self.publicacion.get_absolute_url(), f"/publicacion/{self.publicacion.pk}/"
        )

    def test_url_existe_en_ubicacion_correcta_vista_lista(self):
        respuesta = self.client.get("/")
        self.assertEqual(respuesta.status_code, 200)

    def test_url_existe_en_ubicacion_correcta_vista_detalle(self):
        respuesta = self.client.get(f"/publicacion/{self.publicacion.pk}/")
        self.assertEqual(respuesta.status_code, 200)

    def test_vista_lista_sin_sesion(self):
        respuesta = self.client.get(reverse("inicio"))
        self.assertEqual(respuesta.status_code, 200)
        self.assertContains(respuesta, "Un contenido muy interesante.")
        self.assertContains(respuesta, "Regístrate")
        self.assertNotContains(respuesta, "Editar")
        self.assertTemplateUsed(respuesta, "inicio.html")

    def test_vista_lista_con_sesion(self):
        self.client.force_login(self.usuario)
        respuesta = self.client.get(reverse("inicio"))
        self.assertEqual(respuesta.status_code, 200)
        self.assertContains(respuesta, "Escribe una publicación nueva")
        self.assertContains(respuesta, "Editar")

    def test_vista_detalle_botones_solo_autor(self):
        url = reverse("publicacion_detalle", kwargs={"pk": self.publicacion.pk})
        sin_respuesta = self.client.get("/publicacion/100000/")
        self.assertEqual(sin_respuesta.status_code, 404)

        # Sin sesión: no ve Editar ni Eliminar
        resp_anonimo = self.client.get(url)
        self.assertEqual(resp_anonimo.status_code, 200)
        self.assertContains(resp_anonimo, "Volver al inicio")
        self.assertNotContains(resp_anonimo, "Editar")
        self.assertNotContains(resp_anonimo, "Eliminar")

        # Otro usuario: no ve Editar ni Eliminar
        self.client.force_login(self.otro_usuario)
        resp_otro = self.client.get(url)
        self.assertNotContains(resp_otro, "Editar")
        self.assertNotContains(resp_otro, "Eliminar")

        # Autor: sí ve Editar y Eliminar
        self.client.force_login(self.usuario)
        resp_autor = self.client.get(url)
        self.assertContains(resp_autor, "Editar")
        self.assertContains(resp_autor, "Eliminar")

    def test_crear_publicacion_requiere_sesion(self):
        respuesta = self.client.get(reverse("publicacion_nueva"))
        self.assertRedirects(respuesta, "/cuentas/login/?next=/publicacion/nueva/")

    def test_vista_crear_publicacion(self):
        self.client.force_login(self.usuario)
        respuesta = self.client.post(
            reverse("publicacion_nueva"),
            {"titulo": "Nuevo título", "contenido": "Nuevo texto"},
        )
        self.assertEqual(respuesta.status_code, 302)
        publicacion = Publicacion.objects.get(titulo="Nuevo título")
        self.assertRedirects(respuesta, publicacion.get_absolute_url())
        self.assertEqual(publicacion.contenido, "Nuevo texto")
        self.assertEqual(publicacion.autor, self.usuario)

    def test_vista_crear_publicacion_sin_titulo(self):
        self.client.force_login(self.usuario)
        respuesta = self.client.post(
            reverse("publicacion_nueva"),
            {"titulo": "", "contenido": "Nuevo texto"},
        )
        self.assertEqual(respuesta.status_code, 200)
        self.assertContains(respuesta, "Este campo es obligatorio.")
        self.assertEqual(Publicacion.objects.count(), 1)

    def test_editar_publicacion_requiere_sesion(self):
        url = reverse("publicacion_editar", kwargs={"pk": self.publicacion.pk})
        respuesta = self.client.get(url)
        self.assertRedirects(respuesta, f"/cuentas/login/?next={url}")

    def test_vista_editar_publicacion(self):
        self.client.force_login(self.usuario)
        respuesta = self.client.post(
            reverse("publicacion_editar", kwargs={"pk": self.publicacion.pk}),
            {"titulo": "Título actualizado", "contenido": "Texto actualizado"},
        )
        self.assertEqual(respuesta.status_code, 302)
        self.publicacion.refresh_from_db()
        self.assertEqual(self.publicacion.titulo, "Título actualizado")
        self.assertEqual(self.publicacion.contenido, "Texto actualizado")

    def test_eliminar_publicacion_requiere_sesion(self):
        url = reverse("publicacion_eliminar", kwargs={"pk": self.publicacion.pk})
        respuesta = self.client.post(url)
        self.assertRedirects(respuesta, f"/cuentas/login/?next={url}")
        self.assertTrue(Publicacion.objects.filter(pk=self.publicacion.pk).exists())

    def test_vista_eliminar_publicacion_get_no_borra(self):
        self.client.force_login(self.usuario)
        respuesta = self.client.get(
            reverse("publicacion_eliminar", kwargs={"pk": self.publicacion.pk})
        )
        self.assertEqual(respuesta.status_code, 200)
        self.assertTemplateUsed(respuesta, "publicacion_eliminar.html")
        self.assertTrue(Publicacion.objects.filter(pk=self.publicacion.pk).exists())

    def test_vista_eliminar_publicacion(self):
        self.client.force_login(self.usuario)
        respuesta = self.client.post(
            reverse("publicacion_eliminar", kwargs={"pk": self.publicacion.pk})
        )
        self.assertRedirects(respuesta, reverse("inicio"))
        self.assertFalse(Publicacion.objects.filter(pk=self.publicacion.pk).exists())
