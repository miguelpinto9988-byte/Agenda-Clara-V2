package pe.agendaclara.app;
import java.time.LocalDate;

public final class SeparateTasksTests {
    private static final LocalDate TODAY=LocalDate.of(2026,12,18);
    private static void shouldWarn(String utterance) {
        QuickTaskVoiceParser.Result r=QuickTaskVoiceParser.parse(utterance,TODAY);
        if(!r.multipleTasks||r.cancelled||!r.title.isEmpty()||r.date!=null||r.time!=null)
            throw new AssertionError("Expected separate requests, no payload: "+utterance);
    }
    private static void shouldNotWarn(String utterance) {
        if(QuickTaskVoiceParser.parse(utterance,TODAY).multipleTasks)
            throw new AssertionError("Incorrect warning: "+utterance);
    }
    public static void main(String[] args) {
        String[] yes={
            "Enviar el plan el lunes. Otra tarea: empacar los materiales el miércoles.",
            "Hacer las compras hoy y apunta otra tarea: sacar las copias el lunes.",
            "Anota llamar al banco mañana. Segunda tarea: enviar el DNI el viernes.",
            "Presentar el informe el jueves ahora registra otra tarea enviar la lista mañana",
            "Ordenar las fotos mañana como otra tarea preparar los sobres el domingo",
            "Entregar el trabajo el martes una segunda tarea reservar las entradas el jueves",
            "Guardar la caja dentro de 5 días; y anota otra tarea para traer el libro el sábado",
            "Imprimir el PDF el 21 de diciembre. Como otra tarea corregir el trabajo el 22 de diciembre"
        };
        String[] no={
            "Revisar y enviar el mismo informe mañana a las cuatro de la tarde.",
            "Comprar pan y leche mañana.",
            "Buscar el documento Otra Tarea mañana.",
            "Enviar a Sonia otra tarea para revisar mañana.",
            "Averiguar qué significa otra tarea mañana.",
            "Entregar el afiche mañana. Mejor el domingo.",
            "Entregar el reporte mañana. Avísame dos horas antes.",
            "Copiar mañana la frase «Otra tarea: llamar a Elena el lunes».",
            "Anota mañana lo que el letrero dice. Otra tarea: ordenar la ropa el lunes.",
            "Comprar mañana. Otra tarea: planear algo mañana.",
            "Llamar a Ana el lunes. Otra tarea sin fecha.",
            "Revisar el informe mañana. Otra tarea: corregir el mapa el martes. No guardes esta tarea",
            "Revisar expedientes. Otra tarea: ordenar los archivos el martes.",
            "Ordenar la guía mañana. Otra tarea tiene una fecha el miércoles"
        };
        for(String s:yes)shouldWarn(s);
        for(String s:no)shouldNotWarn(s);
        System.out.println("SEPARATE_TASKS_PASS cases="+(yes.length+no.length));
    }
}
