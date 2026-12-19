package pe.agendaclara.app;
public final class SyllabusOcrOrdinalTests {
  private static int n;
  private static void eq(String input,String expected) {
    String found=SyllabusOcrOrdinalGuard.repair(input);
    if(!expected.equals(found))throw new AssertionError(input+" => "+found);
    n++;
  }
  public static void main(String[] args) {
    eq("SEGUND0 EXAMEN PARCIAL 13/11/2026","SEGUNDO EXAMEN PARCIAL 13/11/2026");
    eq("8 | PR1MER PARCIAL | 02-03-2027","8 | PRIMER PARCIAL | 02-03-2027");
    eq("Examen parcial CUART0 13.11.2026 17:00","Examen parcial CUARTO 13.11.2026 17:00");
    eq("5EXTO EXAMEN 4/3/26","SEXTO EXAMEN 4/3/26");
    eq("PR1MER examen 13/11/2026\r\nTERCER0 PARCIAL 15/02/27\n",
       "PRIMER examen 13/11/2026\r\nTERCERO PARCIAL 15/02/27\n");
    for(String negative:new String[]{
        "No hay SEGUND0 EXAMEN PARCIAL 13/11/2026",
        "SEGUND0 EXAMEN PARCIAL hasta el 13/11/2026",
        "SEGUND0 EXAMEN PARCIAL 13/11/2026 al 17/11/2026",
        "SEGUND0 EXAMEN PARCIAL semana 8", "SEGUND0 EXAMEN PARCIAL\n13/11/2026",
        "SEGUND0 TRABAJO 13/11/2026","SEGUND0 EXAMEN 13/1I/2026", "EXAMEN PARCIAL 2 13/11/2026",
        "0CTAV0 EXAMEN 13/11/2026", "SECCI0N EXAMEN 13/11/2026",
        "SEGUNDO EXAMEN PARCIAL 13/11/2026"})
      eq(negative,negative);
    System.out.println("PASS: "+n+" controles OCR, fechas intactas");
  }
}
