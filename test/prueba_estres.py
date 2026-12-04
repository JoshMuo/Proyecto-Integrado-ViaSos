from locust import HttpUser, task, between

class UsuarioEstres(HttpUser):
    wait_time = between(0.1, 0.5)

    @task(3)
    def cargar_inicio(self):
        self.client.get("/")

    @task(1)
    def cargar_ingresar(self):
        self.client.get("/ingresar/")

 #PRUEBA DE RENDIMIENTO PARA LA PAGINA DE REGISTRO


 