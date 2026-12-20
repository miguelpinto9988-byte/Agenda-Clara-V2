package pe.agendaclara.app;
import java.time.LocalDate;
public class DatedObligationsTests {
    public static void main(String[] args){
        var today=LocalDate.of(2026,12,18);
        String[] split={
            "Hacer el mapa el lunes y también tengo que comprar cartulina el viernes",
            "Pagar la cuenta mañana; además debo regresar la llave el lunes",
            "Tengo que ordenar la sala el martes. Y además necesito buscar las bolsas el jueves",
            "Lavar la ropa el viernes a las siete de la mañana y también debo tender las cortinas el domingo",
            "Imprimir la carátula el lunes. También, hay que guardar la agenda el miércoles"
        };
        for(String s:split){
            var r=QuickTaskVoiceParser.parse(s,today);
            if(!r.multipleTasks||r.cancelled||!r.title.isEmpty())throw new AssertionError(s+" became "+r.title);
        }
        String[] keep={
            "Comprar pan y también frutas el lunes",
            "Lavar y tender el mismo uniforme mañana",
            "Borrar los archivos el lunes y además debo guardar los archivos el lunes",
            "Dictar el texto «Pagar mañana y también debo revisar los recibos el lunes»",
            "Leer el mensaje el lunes y también debo comprar pan el martes",
            "Pagar la cuenta mañana y además debo regresar la llave",
            "Pagar mañana y también necesito revisar la misma cuenta el lunes",
            "Pagar mañana y además debo devolver el cable el lunes si llega la caja",
            "Pagar la cuenta mañana y además debo regresar la llave el lunes a las cuatro",
            "Pagar la cuenta mañana y además debo regresar la llave el lunes, avísame una hora antes",
            "Pagar la cuenta mañana y además debo regresar la llave el lunes o el martes",
            "Pagar la cuenta mañana. Además debo regresar la llave el lunes. No registres esta tarea"
        };
        for(String s:keep)if(QuickTaskVoiceParser.parse(s,today).multipleTasks)throw new AssertionError(s+" triggered split");
        System.out.println("VOICE_DATED_OBLIGATIONS_PASS");
    }
}
