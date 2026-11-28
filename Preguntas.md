1. ¿Por qué usamos UserMixin?
Utilizamos UserMixin porque proporciona a nuestra clase Usuario las funciones y propiedades necesarias para trabajar con Flask-Login.

Nos permite gestionar la autenticación de los usuarios, por ejemplo:
- Saber si un usuario ha iniciado sesión.
- Obtener el identificador del usuario.
- Comprobar si está autenticado.
- Gestionar sesiones y permisos de acceso.
En pocas palabras: UserMixin facilita la integración de nuestro modelo Usuario con Flask-Login sin tener que programar manualmente todas esas funciones.

2. ¿Por qué no guardamos la contraseña en texto plano?
Porque representa un riesgo de seguridad. Si alguien consigue acceder a nuestra base de datos, podría ver directamente las contraseñas de todos los usuarios.

En nuestro proyecto utilizamos generate_password_hash() para convertir la contraseña en un hash antes de almacenarla.

Posteriormente, utilizamos check_password_hash() para comprobar si la contraseña introducida coincide con el hash almacenado.

En pocas palabras: no guardamos las contraseñas en texto plano para proteger la información de los usuarios. Utilizamos hashes para evitar que las contraseñas originales queden expuestas si nuestra base de datos es comprometida.