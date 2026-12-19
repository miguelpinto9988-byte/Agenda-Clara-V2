set -euo pipefail
dst=AgendaClara/app/src/debug/assets/qa_syllabus
mkdir -p "$dst"
file(){ local name="$1" hash="$2" url="$3"; curl --fail --location --silent --show-error --retry 2 --max-time 75 "$url" -o "$dst/$name.pdf"; if [ "$hash" != staged ];then printf '%s  %s\n' "$hash" "$dst/$name.pdf" | sha256sum -c -;fi; }
file metod e6b6de73f329bb3b43a9e94fb07edf4f0dabd29a1b0f1762c2204681488d928f 'https://fec.unsa.edu.pe/wp-content/uploads/2022/09/SILABO-470-INTRODUCCION-A-LA-METODOLOGIA-DE-LA-INVESTIGACION-CIENTIFICA-Ano-2023-Ciclo-B.pdf'
file economia d4d1c25a3e7a339fddd61ee571150fdc9dc6a4aee2594bcc1c60ffcb51065450 'https://fec.unsa.edu.pe/wp-content/uploads/2022/09/SILABO-470-PROBLEMAS-ACTUALES-DE-LA-ECONOMIA-Ano-2023-Ciclo-B.pdf'
file salud ca7a8041db7eff921700d7b7a82cb3205cec4d69be2c0fe93c74defdd4a53255 'https://fec.unsa.edu.pe/wp-content/uploads/2025/10/SILABO-470-EDUCACION-PARA-LA-SALUD-Ano-2025-Ciclo-B.pdf'
file anest db2df1787ac296408979c42d055f5178a1f88e550612dafaae94d46bca79e6cb 'https://hrloreto.gob.pe/wp-content/uploads/2025/04/SILABO-ANESTESIOLOGIA-II.pdf'
file ingles bc1b92a10285f8b082ef2bc0a89e0269e2217899d260fd4c4a686d47939cefa1 'https://fec.unsa.edu.pe/wp-content/uploads/2022/09/SILABO-470-INGLES-Ano-2024-Ciclo-B.pdf'
file estadistica 2d9572d3876c97e9e7ef4332e382f376f8918a9d9416d35a13f171d1e23637a9 'https://fec.unsa.edu.pe/wp-content/uploads/2022/09/SILABO-470-ESTADISTICA-PARA-ECONOMISTAS-3-Ano-2022-Ciclo-A.pdf'
file economiapolitica e61dee2d452e0b06878d17a61ad9eeb59c84c90c2fb7eb097040ce36026a7d60 'https://fec.unsa.edu.pe/wp-content/uploads/2021/04/SILABO-470-ECONOMIA-POLITICA-1-Ano-2020-Ciclo-A.pdf'
file sinfechas 715ddfb0c62a262aef979bddcba01816ded7f42d7708a65ffd73f2317c2e095f 'https://fec.unsa.edu.pe/wp-content/uploads/2021/04/SILABO-470-INVESTIGACION-ECONOMICA-1-Ano-2020-Ciclo-A.pdf'
file unfv c8979df71427d698aa4d4428b2eb8a7370a306e4bb32ca9177f20f694e0c0c27 'https://web.unfv.edu.pe/facultades/fic/images/oficinas/departamento_academico/silabos_2019/VIII_CICLO/Costos_y_Presupuestos.pdf'
file lasalle6746 bfd19c2deb671d246af931b2366155d9656f0f3a2b2012757f9d2774b659ddb9 'https://servicios.ulasalle.edu.pe/recursos_portalacademico_slb/2024-I/6746/silabo.pdf'
file lasalle6814 0ba9e07042c6259bf390d04a7978ad342730b9cd44234e83fece5da191a8d9c6 'https://servicios.ulasalle.edu.pe/recursos_portalacademico_slb/2024-I/6814/silabo.pdf'
file lasalle8016 3e79aff52b8cfe75d4a82219a0af64b20e98e2940f1f20ee92c043ca9ebd923b 'https://servicios.ulasalle.edu.pe/recursos_portalacademico_slb/2025-I/8016/silabo.pdf'
file tesis 8efb98a3866f9d209cb4bdf0db5fea534c0a835adddd712d794b59d959014536 'https://fec.unsa.edu.pe/wp-content/uploads/2022/09/SILABO-470-TESIS-2-Ano-2022-Ciclo-B-1.pdf'
file transporte b064f2583091bef501ee07b55137bcba634801a69b461ef13974af0129b1fb54 'https://daa.unac.edu.pe/images/SILABUS-FACULTADES/ESC-ING-QUIMICA/2022-B/SEXTO-CICLO-FEN%C3%93MENOS%20DE%20TRANSPORTE.pdf'
file unfv_transito 35666a78faa58f1bb787ab5c98748252840297e3065ee5bcb53814bb884e0267 'https://web.unfv.edu.pe/facultades/fic/images/oficinas/departamento_academico/silabos_2019/VIII_CICLO/Ingenieria_de_Transito.pdf'
file tesis2025 5013e65888cd589b659a6f8a40ada6ea0dc2d3cf6112f2dccf12d72fffc9eaad 'https://fec.unsa.edu.pe/wp-content/uploads/2025/12/SILABO-470-TESIS-1-Ano-2025-Ciclo-A-1.pdf'
file problemas2025 f708d53d60926b73d67c44a05dea6d974057625282d44db5d8a9ad74cb458a6c 'https://fec.unsa.edu.pe/wp-content/uploads/2025/10/SILABO-470-PROBLEMAS-ACTUALES-DE-LA-ECONOMIA-Ano-2025-Ciclo-B.pdf'
file trabajo2025 bee278855a6072b907afa6e3073d1cfc88b1d0b1106ce88ca6b060e90b3e474a 'https://fec.unsa.edu.pe/wp-content/uploads/2025/10/SILABO-470-METODOLOGIA-DEL-TRABAJO-ACADEMICO-Ano-2025-Ciclo-B.pdf'
file matematicas2025 9fdfa3f78cd875b843ae8e4ef3ee68ba2e1f6027329fd7fcbdf39a6bfbbdbf3e 'https://fec.unsa.edu.pe/wp-content/uploads/2025/12/SILABO-470-MATEMATICAS-PARA-ECONOMISTAS-I-Ano-2025-Ciclo-A-1.pdf'
file comercio2025 80574f1a7a56ca5f75ffbd78886ae2d8be59a597a58e1f0d57ac8c3b38d6d507 'https://fec.unsa.edu.pe/wp-content/uploads/2025/12/SILABO-470-COMERCIO-EXTERIOR-Ano-2025-Ciclo-A-1.pdf'
