console.log("Página de Gestión de Tareas cargada correctamente");

function eliminar(){
    var x = confirm("¿Estás seguro de que deseas eliminar este usuario?");
    if (x) {
        return true;
    } else {
        return false;
    }
}

// Registro: muestra sólo los campos que corresponden al tipo de usuario elegido
document.addEventListener("DOMContentLoaded", function () {
    var rol = document.getElementById("id_rol");
    var cliente = document.getElementById("campos-cliente");
    var trabajador = document.getElementById("campos-trabajador");
    if (!rol || !cliente || !trabajador) {
        return;
    }
    function actualizar() {
        cliente.style.display = (rol.value === "2") ? "block" : "none";
        trabajador.style.display = (rol.value === "3") ? "block" : "none";
    }
    rol.addEventListener("change", actualizar);
    actualizar();
});
