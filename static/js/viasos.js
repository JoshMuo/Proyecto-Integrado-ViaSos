(() => {
  "use strict";
  const NAME_PATTERN = /^[\p{L}]+(?:[ '\-’][\p{L}]+)*$/u;
  const EMAIL_PATTERN = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
  const PHONE_PATTERN = /^(?:\+?56)?9\d{8}$/;
  const LIMITES = {nombre:50, apellido:60, correo_electronico:254, telefono:20, direccion:160,
    fecha_nacimiento:10, alergias:250, enfermedades:250, medicamentos:250,
    grupo_sanguineo:24, otros_antecedentes:1000, respuesta_secreta:100, descripcion:120,
    asunto:120, mensaje:2000, respuesta:2000};

  const normalizePhone = value => value.replace(/\D/g, "");
  const todayLocal = () => {
    const now = new Date();
    return new Date(now.getTime() - now.getTimezoneOffset() * 60000).toISOString().slice(0, 10);
  };
  function addError(form, message) {
    let box = form.querySelector("[data-js-error]");
    if (!box) {
      box = document.createElement("p");
      box.className = "js-form-error";
      box.dataset.jsError = "";
      box.setAttribute("role", "alert");
      box.setAttribute("aria-live", "polite");
      form.prepend(box);
    }
    box.textContent = message;
  }
  function clearError(form) {
    const box = form.querySelector("[data-js-error]");
    if (box) box.remove();
  }
  function setFieldError(field, message) {
    field.setCustomValidity(message);
    field.setAttribute("aria-invalid", "true");
    if (field.dataset.originalDescribedby === undefined) {
      field.dataset.originalDescribedby = field.getAttribute("aria-describedby") || "";
    }
    if (!field.id) field.id = "field-" + Math.random().toString(36).slice(2, 10);
    const errorId = field.id + "-error";
    let note = document.getElementById(errorId);
    if (!note) {
      note = document.createElement("small");
      note.id = errorId;
      note.className = "field-validation-error";
      field.insertAdjacentElement("afterend", note);
    }
    note.textContent = message;
    field.setAttribute("aria-describedby", errorId);
  }
  function clearFieldError(field) {
    field.setCustomValidity("");
    field.removeAttribute("aria-invalid");
    const note = field.id ? document.getElementById(field.id + "-error") : null;
    if (note) note.remove();
    const original = field.dataset.originalDescribedby || "";
    if (original) field.setAttribute("aria-describedby", original);
    else field.removeAttribute("aria-describedby");
    delete field.dataset.originalDescribedby;
  }
  function setLimits(field) {
    if (!(field instanceof HTMLInputElement || field instanceof HTMLTextAreaElement)) return;
    const limit = LIMITES[field.name];
    if (limit && !field.hasAttribute("maxlength")) field.maxLength = limit;
  }
  function phoneValid(value) {
    const raw = value.trim();
    if (!raw) return true;
    if (!/^\+?[0-9\s().-]+$/.test(raw)) return false;
    return PHONE_PATTERN.test(normalizePhone(raw));
  }

  document.addEventListener("DOMContentLoaded", () => {
    const menu = document.querySelector("[data-mobile-menu]");
    if (menu) menu.addEventListener("click", () => {
      const open = document.body.classList.toggle("nav-open");
      menu.setAttribute("aria-expanded", String(open));
    });

    document.querySelectorAll("input, textarea").forEach(setLimits);
    document.querySelectorAll('input[type="date"][name="fecha_nacimiento"]').forEach(field => {
      field.max = todayLocal();
    });

    document.addEventListener("input", event => {
      const field = event.target;
      if (!(field instanceof HTMLInputElement || field instanceof HTMLTextAreaElement)) return;
      setLimits(field);
      clearFieldError(field);
      if (field.form) clearError(field.form);
    });

    document.querySelectorAll('input[type="email"]').forEach(field => {
      field.addEventListener("blur", () => {
        if (field.value && !EMAIL_PATTERN.test(field.value.trim())) setFieldError(field, "Ingresa un correo válido, con @ y un dominio.");
        else clearFieldError(field);
      });
    });
    document.querySelectorAll("[data-chilean-phone]").forEach(field => {
      field.addEventListener("blur", () => {
        if (!phoneValid(field.value)) setFieldError(field, "Ingresa un teléfono móvil chileno válido, por ejemplo +56 9 1234 5678.");
        else clearFieldError(field);
      });
    });
    document.querySelectorAll('input[type="date"][name="fecha_nacimiento"]').forEach(field => {
      field.addEventListener("change", () => {
        if (field.value && field.value > todayLocal()) setFieldError(field, "La fecha de nacimiento no puede ser futura.");
        else clearFieldError(field);
      });
    });

    // Abre la aplicación SMS nativa con un mensaje preparado para el titular.
  // encodeURIComponent protege tildes, espacios y signos en Android y iOS.
  document.addEventListener("click", event => {
    const enlace = event.target.closest("[data-sms-contact]");
    if (!enlace) return;

    const telefono = (enlace.dataset.telefono || "").trim();
    const numeroLimpio = telefono.replace(/(?!^\\+)\\D/g, "");
    const digitos = numeroLimpio.replace(/\\D/g, "");
    if (!digitos) {
      event.preventDefault();
      window.alert("Este contacto no tiene un número de teléfono válido registrado.");
      return;
    }

    const titular = (enlace.dataset.titular || "la persona titular").trim();
    const mensaje = `ALERTA DE EMERGENCIA: Se ha escaneado la ficha médica QR de ${titular}. Podría requerir asistencia. Nota: Por seguridad, intenta comunicarte primero con ${titular} para confirmar la situación y descartar falsas alarmas o engaños.`;
    enlace.href = `sms:${numeroLimpio}?body=${encodeURIComponent(mensaje)}`;
  });

  document.querySelectorAll("form").forEach(form => {
      form.addEventListener("submit", event => {
        clearError(form);
        for (const field of form.querySelectorAll("[data-person-name]")) {
          if (field.value.trim() && !NAME_PATTERN.test(field.value.trim())) {
            event.preventDefault();
            setFieldError(field, "Usa solo letras, espacios, apóstrofes o guiones.");
            field.reportValidity();
            addError(form, "Revisa los campos de nombre: solo admiten letras y separadores habituales.");
            return;
          }
        }
        const email = form.querySelector('input[type="email"]');
        if (email && email.value && !EMAIL_PATTERN.test(email.value.trim())) {
          event.preventDefault();
          setFieldError(email, "Ingresa un correo válido, con @ y un dominio.");
          email.reportValidity();
          addError(form, "El correo electrónico no tiene un formato válido.");
          return;
        }
        for (const phone of form.querySelectorAll("[data-chilean-phone]")) {
          if (!phoneValid(phone.value)) {
            event.preventDefault();
            setFieldError(phone, "Ingresa un teléfono móvil chileno válido, por ejemplo +56 9 1234 5678.");
            phone.reportValidity();
            addError(form, "Hay un teléfono con formato incorrecto.");
            return;
          }
        }
        const date = form.querySelector('input[type="date"][name="fecha_nacimiento"]');
        if (date && date.value && date.value > todayLocal()) {
          event.preventDefault();
          setFieldError(date, "La fecha de nacimiento no puede ser futura.");
          date.reportValidity();
          addError(form, "La fecha de nacimiento no es válida.");
          return;
        }
        if (form.matches("[data-qr-create]")) {
          const nameField = form.querySelector("[data-qr-name]");
          const newName = (nameField?.value || "").trim().replace(/\s+/g, " ").toLocaleLowerCase("es");
          const existing = Array.from(document.querySelectorAll(".qr-card .qr-info b"))
            .map(node => node.textContent.trim().replace(/\s+/g, " ").toLocaleLowerCase("es"));
          if (newName && existing.includes(newName)) {
            event.preventDefault();
            addError(form, "ERROR, NOMBRE DEL QR DUPLICADO");
            setFieldError(nameField, "Este nombre ya está asignado a otro QR.");
            nameField.reportValidity();
            return;
          }
        }
        const password = form.querySelector('input[name="contrasena"]');
        const confirm = form.querySelector('input[name="confirmar_contrasena"]');
        if (password && confirm) {
          const name = (form.querySelector('input[name="nombre"]')?.value || "").trim().toLocaleLowerCase("es");
          const surname = (form.querySelector('input[name="apellido"]')?.value || "").trim().toLocaleLowerCase("es");
          const emailLocal = (form.querySelector('input[name="correo_electronico"]')?.value || "").split("@")[0].toLocaleLowerCase("es");
          const value = password.value;
          const personal = [name, surname, emailLocal].some(part => part.length >= 3 && value.toLocaleLowerCase("es").includes(part));
          const strong = value.length >= 12 && value.length <= 128 && /[A-Z]/.test(value) &&
            /[a-z]/.test(value) && /\d/.test(value) && /[^A-Za-z0-9]/.test(value) && !personal;
          if (!strong) {
            event.preventDefault();
            setFieldError(password, "Combina 12 caracteres, mayúsculas, minúsculas, números y símbolos; evita datos personales.");
            password.reportValidity();
            addError(form, "La contraseña no cumple los requisitos de seguridad.");
            return;
          }
        }
        if (password && confirm && password.value !== confirm.value) {
          event.preventDefault();
          setFieldError(confirm, "Las contraseñas no coinciden.");
          confirm.reportValidity();
          addError(form, "Las contraseñas no coinciden.");
        }
      });
    });
  });
})();