package pe.agendaclara.app;
import java.util.List;
class SyllabusExamMentionTests {
  static int count(String line){
    return (int)SyllabusImportPipeline.extract(List.of(new SyllabusEventParser.Page(2,line)))
        .stream().filter(e->"Examen".equals(e.type)).count();
  }
  static void expect(String line,int n){int m=count(line);if(m!=n)throw new AssertionError(m+" != "+n+": "+line);}
  public static void main(String[] a){
    expect("Trabajo autónomo en preparación para el examen final.",0);
    expect("Evaluación de resultados (ER). Se realiza mediante la aplicación de un examen parcial (EP) y otro examen final (EF).",0);
    expect("Al Sistema de Ingreso de Notas de la Facultad. Por la naturaleza de la asignatura el examen final.",0);
    expect("Examen final: Tiene carácter integrador y evalúa las cuatro unidades.",1);
    expect("Semana 16 | Examen final",1);
    expect("Examen final | 15/12/2025",1);
    expect("Primer examen parcial 05-05-2025",1);
    expect("Examen final hasta el 06 de julio",1);
    expect("Examen final: en preparación para el examen de otra asignatura. 15/12/2025",1);
    System.out.println("SYLLABUS_EXAM_MENTION_PASS");
  }
}
