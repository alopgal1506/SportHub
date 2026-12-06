console.log("Página de Gestión de Tareas cargada correctamente");

function eliminar(){
    var x = confirm("¿Estás seguro de que deseas eliminar este usuario?");
    if (x) {
        return true;
    } else {
        return false;
    }
}