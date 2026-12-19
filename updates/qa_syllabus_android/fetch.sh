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
