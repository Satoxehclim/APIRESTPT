import base64

from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from .models import Tarea

User = get_user_model()


def build_basic_auth_header(username: str, password: str) -> str:
    token = base64.b64encode(f'{username}:{password}'.encode('utf-8')).decode('utf-8')
    return f'Basic {token}'


class TareaModelTests(APITestCase):
    def test_str_retorna_nombre_de_la_tarea(self):
        tarea = Tarea.objects.create(nombre='Preparar entrega')
        self.assertEqual(str(tarea), 'Preparar entrega')
        self.assertFalse(tarea.completada)


class TareaAPITests(APITestCase):
    def setUp(self):
        self.username = 'tester'
        self.password = 'TestPass123!'
        self.user = User.objects.create_user(
            username=self.username,
            password=self.password,
        )
        self.auth_header = build_basic_auth_header(self.username, self.password)
        self.list_url = reverse('tarea-list')
        self.tarea = Tarea.objects.create(
            nombre='Revisar documentación',
            completada=False,
        )
        self.detail_url = reverse('tarea-detail', args=[self.tarea.id])

    def _authenticate(self):
        self.client.credentials(HTTP_AUTHORIZATION=self.auth_header)

    def test_acceso_sin_credenciales_retorna_401(self):
        self.assertEqual(self.client.get(self.list_url).status_code, status.HTTP_401_UNAUTHORIZED)
        self.assertEqual(
            self.client.post(self.list_url, {'nombre': 'Sin auth'}, format='json').status_code,
            status.HTTP_401_UNAUTHORIZED,
        )
        self.assertEqual(self.client.get(self.detail_url).status_code, status.HTTP_401_UNAUTHORIZED)
        self.assertEqual(
            self.client.patch(self.detail_url, {'completada': True}, format='json').status_code,
            status.HTTP_401_UNAUTHORIZED,
        )
        self.assertEqual(self.client.delete(self.detail_url).status_code, status.HTTP_401_UNAUTHORIZED)

    def test_credenciales_invalidas_retorna_401(self):
        self.client.credentials(
            HTTP_AUTHORIZATION=build_basic_auth_header(self.username, 'clave-incorrecta')
        )
        response = self.client.get(self.list_url)
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_listar_tareas_autenticado(self):
        self._authenticate()
        response = self.client.get(self.list_url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]['id'], self.tarea.id)
        self.assertEqual(response.data[0]['nombre'], 'Revisar documentación')
        self.assertFalse(response.data[0]['completada'])
        self.assertIn('fecha_creacion', response.data[0])

    def test_obtener_detalle_tarea_autenticado(self):
        self._authenticate()
        response = self.client.get(self.detail_url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['id'], self.tarea.id)
        self.assertEqual(response.data['nombre'], self.tarea.nombre)

    def test_obtener_tarea_inexistente_retorna_404(self):
        self._authenticate()
        url = reverse('tarea-detail', args=[9999])
        response = self.client.get(url)

        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_crear_tarea_autenticado(self):
        self._authenticate()
        payload = {'nombre': 'Escribir pruebas unitarias', 'completada': False}
        response = self.client.post(self.list_url, payload, format='json')

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Tarea.objects.count(), 2)
        self.assertEqual(response.data['nombre'], payload['nombre'])
        self.assertFalse(response.data['completada'])
        self.assertIn('id', response.data)
        self.assertIn('fecha_creacion', response.data)

    def test_crear_tarea_sin_nombre_retorna_400(self):
        self._authenticate()
        response = self.client.post(self.list_url, {'completada': True}, format='json')

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('nombre', response.data)

    def test_actualizar_parcial_tarea_patch(self):
        self._authenticate()
        response = self.client.patch(
            self.detail_url,
            {'completada': True},
            format='json',
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.tarea.refresh_from_db()
        self.assertTrue(self.tarea.completada)
        self.assertEqual(self.tarea.nombre, 'Revisar documentación')

    def test_actualizar_completa_tarea_put(self):
        self._authenticate()
        payload = {'nombre': 'Documentación actualizada', 'completada': True}
        response = self.client.put(self.detail_url, payload, format='json')

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.tarea.refresh_from_db()
        self.assertEqual(self.tarea.nombre, 'Documentación actualizada')
        self.assertTrue(self.tarea.completada)

    def test_eliminar_tarea_delete(self):
        self._authenticate()
        response = self.client.delete(self.detail_url)

        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(Tarea.objects.filter(id=self.tarea.id).exists())
