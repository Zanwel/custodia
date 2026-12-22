# Gestión del servicio

## Instalación y servicio

Ejecuta las órdenes desde el directorio de Custodia. `./custodia doctor` busca los ejecutables en el `PATH` de la terminal y en las [ubicaciones habituales de los agentes](../integrations/coding-agents.md#disponibilidad), y comprueba que el servidor anuncia el modelo y una ventana suficiente cuando publica ese dato. Comprueba por separado que Bubblewrap funciona en tu equipo y que tienes una sesión iniciada en los agentes de nube que quieras usar. Puedes ejecutar `./custodia test` con el motor apagado.

| Si necesitas… | Usa… |
| --- | --- |
| Ver el arranque en la terminal o trabajar sin systemd | `./custodia serve` y `Ctrl+C` para salir |
| Arrancar en segundo plano con systemd de usuario | `./custodia` inicia la unidad instalada o crea una temporal si aún no la hay. `./custodia install` instala y activa la unidad permanente |
| Comprobar el panel | `./custodia status` consulta el panel en `127.0.0.1:4317`. Si elegiste otro puerto, añade `--port PUERTO` también a las órdenes que contacten con el panel |
| Comprobar qué servicio está activo | `systemctl --user status custodia-local.service` |
| Instalar la pantalla virtual opcional | `./custodia display` descarga paquetes con `apt-get` y los extrae con `dpkg-deb` |
| Retirar el servicio permanente | `./custodia uninstall` detiene la unidad, retira su archivo y el enlace de esta instalación y conserva los datos |

La instalación escribe `~/.config/systemd/user/custodia-local.service` con las rutas de Custodia, Python, la raíz de proyectos y los directorios detectados de OpenCode y Node. El servicio también encuentra los agentes instalados después en sus [ubicaciones habituales](../integrations/coding-agents.md#disponibilidad): pulsa **Comprobar** en Configuración. Si alguno está en otra carpeta, comprueba los ejecutables en **Configuración → Diagnóstico** y reinstala el servicio desde la nueva ubicación. Si la orden `custodia` no se encuentra, revisa `~/.local/bin` en tu `PATH` o usa `./custodia`.

Para cambiar de puerto en primer plano, usa por ejemplo `./custodia serve --port 4400`. La instalación permanente guarda el puerto en la unidad. Para cambiarlo, pausa el trabajo y ejecuta `./custodia install --port 4400`. Usa el mismo puerto en las órdenes que contacten con el panel, como `./custodia status --port 4400`. Se admiten puertos del 1024 al 65535.

En WSL2 sin una sesión de systemd de usuario disponible, utiliza el modo en primer plano. Si usas un servicio permanente y quieres mantener el gestor de usuario al cerrar sesión, puedes habilitarlo con `loginctl enable-linger "$USER"`. El servicio necesita que la distribución esté en funcionamiento.

## Actualizar Custodia

Ejecuta `custodia update --check` para ver si hay cambios en [main de GitHub](https://github.com/Zanwel/custodia/tree/main). La consulta descarga los objetos de Git y actualiza la referencia `origin/main`. Puedes hacerla durante una sesión porque conserva los archivos de trabajo y el panel en ejecución.

Para instalar los cambios, ejecuta `custodia update`. Si cambiaste el puerto, indica el mismo que usa el panel, por ejemplo `custodia update --port 4400`. La orden actúa sobre el clon de Custodia al que apunta el ejecutable, incluso cuando la invocas desde otra carpeta.

- **Instalación.** Necesitas un clon en la rama `main` con `origin` apuntando a `Zanwel/custodia` en GitHub por HTTPS o SSH. Custodia solo admite un avance directo de Git. Si tienes commits locales que ya incluyen la última versión, los conserva. Si las ramas han divergido, hay cambios pendientes o una operación de Git en curso, revisa `git status` y el historial antes de reintentar.
- **Sesiones.** Mientras haya trabajo en curso, la actualización se detiene sin interrumpirlo. Pausa la cola y espera al cierre de los turnos para reintentar. Durante la aplicación de cambios y el reinicio se bloquea el inicio de nuevos turnos.
- **Panel.** Si el servicio de usuario está activo, Custodia verifica su proceso y su directorio, lo reinicia tras aplicar los cambios y comprueba que responde. Si estaba detenido, sigue detenido. Si usas `custodia serve`, ciérralo con `Ctrl+C` y vuelve a abrirlo después. Si falla el reinicio, el código ya está actualizado. Comprueba `systemctl --user status custodia-local.service` y los registros con `journalctl --user -u custodia-local.service`.

Si tu versión aún no reconoce `update`, espera a que terminen las sesiones y detén el panel. Desde el clon oficial limpio en `main`, ejecuta una vez `git pull --ff-only origin main` y vuelve a iniciar Custodia.
