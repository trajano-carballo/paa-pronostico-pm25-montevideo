# Cómo hacer tu commit en el repo (para Gael y Bruno)

**Objetivo:** que cada integrante haga al menos un commit real desde su propia cuenta de GitHub,
así las contribuciones quedan identificables. Son unos 20 minutos.

> **Importante:** háganlo **de a uno** (primero uno y, cuando terminó, el otro) y **recién
> después** de que César avise que mergeó la rama `entrega-final` a `main`. Así se evitan conflictos.

Todos los comandos son para **PowerShell** en Windows. Cada bloque dice si necesita permisos de
administrador.

---

## 1. Crear la cuenta de GitHub (si no tenés)

1. Entrá a <https://github.com/signup> y creá la cuenta. Usá un correo que revises.
2. Confirmá el correo con el mensaje que te manda GitHub.
3. **Pasale tu nombre de usuario a César** (por ejemplo, `gael-paulo`).

## 2. Aceptar la invitación al repo

**Lo que hace César** (como dueño del repo): en
<https://github.com/trajano-carballo/paa-pronostico-pm25-montevideo>, entra a
**Settings → Collaborators → Add people**, escribe tu usuario y elige **Add to repository**.

**Lo que hacés vos:**
1. Te llega un correo de GitHub con el asunto *"invited you to collaborate"*. Abrilo y tocá
   **View invitation**. También podés entrar a <https://github.com/notifications>.
2. Tocá **Accept invitation**.
3. Comprobá que podés abrir el repo:
   <https://github.com/trajano-carballo/paa-pronostico-pm25-montevideo>.

La invitación vence a los 7 días. Si venció, pedile a César que la mande de nuevo.

## 3. Instalar Git for Windows

1. Bajá el instalador de <https://git-scm.com/download/win> (la opción *64-bit Git for Windows Setup*).
2. Ejecutalo y dejá **todas las opciones por defecto** (siguiente, siguiente…). Esto instala
   también *Git Credential Manager*, que te deja iniciar sesión en GitHub desde el navegador.
3. Cerrá y volvé a abrir PowerShell. Comprobá que quedó instalado:

```powershell
# Usuario Estándar
git --version
```

Tiene que mostrar algo como `git version 2.x.x`. (El instalador puede pedir permiso de
administrador al ejecutarse. Los comandos de esta guía no lo necesitan.)

## 4. Decirle a Git quién sos

Usá **el mismo correo de tu cuenta de GitHub**. Si no coincide, el commit no aparece a tu nombre.

```powershell
# Usuario Estándar
git config --global user.name "Tu Nombre Apellido"
git config --global user.email "el-correo-de-tu-cuenta@ejemplo.com"
git config --global --list
```

Si en GitHub tenés activada la opción de ocultar tu correo (*Settings → Emails → Keep my email
addresses private*), usá el correo que termina en `@users.noreply.github.com` que aparece en esa
misma página.

## 5. Clonar el repo y entrar a la carpeta

```powershell
# Usuario Estándar
cd $HOME\Documents
git clone https://github.com/trajano-carballo/paa-pronostico-pm25-montevideo.git
cd paa-pronostico-pm25-montevideo
```

La primera vez se abre el navegador para iniciar sesión en GitHub. Elegí **Sign in with your
browser** y autorizá.

## 6. Traer lo último antes de empezar

Siempre, antes de editar:

```powershell
# Usuario Estándar
git switch main
git pull
```

## 7. Qué editar

Abrí los archivos con cualquier editor (Bloc de notas, VS Code…).

1. **`CONTRIBUCIONES.md`:** agregá **tu fila** debajo de la de César, con las mismas columnas
   (*Integrante*, *Trabajo conjunto* y *Tareas en las que se especializó*) y con tus palabras.
   No toques las filas de los demás.
2. **`registro_uso_IA.md`:** solo si usaste IA (ChatGPT, Gemini u otra). Agregá **tus**
   entradas en la sección *Registro de usos*, una por cada uso relevante, con este formato:

```markdown
### AAAA-MM-DD — Título corto de qué hiciste

- **Herramienta y modelo:** (por ejemplo, ChatGPT, GPT-5.6 Sol)
- **Quién la usó:** Tu Nombre

**Prompt (literal):**

> Copiá acá el texto exacto que escribiste.

**Respuesta (resumen fiel o extracto):** qué respondió.

**Uso dado:** qué parte usaste y dónde (notebook, informe, sección).

**Cómo se verificó:** cómo comprobaste que estaba bien.
```

Los prompts tienen que ser **los reales**: copialos del historial del chat. No los reescribas
de memoria. Si no encontrás un chat, no lo inventes: dejá la entrada con `TODO`.

## 8. Guardar el cambio y subirlo

```powershell
# Usuario Estándar
git status
git add CONTRIBUCIONES.md registro_uso_IA.md
git commit -m "Completar contribuciones y registro de IA de Tu Nombre"
git push
```

`git status` te muestra qué archivos cambiaste. En el `git add`, poné solo los que editaste.

## 9. Si el push es rechazado

Si `git push` dice algo como `rejected` o `fetch first`, es porque alguien subió cambios antes:

```powershell
# Usuario Estándar
git pull --rebase
git push
```

**Si aparece un conflicto** (Git dice `CONFLICT` en algún archivo):
1. Abrí ese archivo. Vas a ver bloques así:
   ```text
   <<<<<<< HEAD
   (lo que ya estaba en GitHub)
   =======
   (tu cambio)
   >>>>>>> ...
   ```
2. Dejá el texto como tiene que quedar (normalmente, **las dos cosas**: la fila del otro y la tuya)
   y borrá las tres líneas de marcas (`<<<<<<<`, `=======` y `>>>>>>>`).
3. Guardá el archivo y seguí:

```powershell
# Usuario Estándar
git add CONTRIBUCIONES.md registro_uso_IA.md
git rebase --continue
git push
```

Si algo se complica, cortá todo con `git rebase --abort` y avisale a César antes de seguir.

## 10. Verificar en GitHub que el commit es tuyo

1. Entrá a <https://github.com/trajano-carballo/paa-pronostico-pm25-montevideo/commits/main>.
2. Tu commit tiene que aparecer arriba, **con tu foto y tu usuario** al lado.
3. Si aparece sin foto o con otro nombre, el correo del paso 4 no coincide con el de tu cuenta.
   Avisale a César: no hace falta borrar nada, se arregla agregando ese correo a tu cuenta
   (*Settings → Emails*).
4. También podés mirar <https://github.com/trajano-carballo/paa-pronostico-pm25-montevideo/graphs/contributors>.

Cuando terminen los dos, César crea el tag `v1.0-entrega-final`.
