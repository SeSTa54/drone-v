#!/usr/bin/env bash
# Katalog modellerinde uçtan uca entegrasyon testleri (VM içinde, GUI açık). Kullanım:
#   source /opt/ros/jazzy/setup.bash && source ~/ros2_ws/install/setup.bash
#   e2e/kos_katalog.sh ~/src/PX4-Autopilot runs/katalog [gövde_önekleri...]
# Her gövde öneki için kurulu airframe'lerden (<id>_gz_<önek>*) en yenisi seçilir. Modeller sırayla koşar;
# bir koşu başarısız olsa da sonraki devam eder. Yalnız kendi başlattığı süreçleri durdurur.
set -u
PX4=${1:?PX4 klasörü}
OUT=${2:?çıktı klasörü}
shift 2
HERE=$(cd "$(dirname "$0")" && pwd)
export PYTHONPATH="$HERE${PYTHONPATH:+:$PYTHONPATH}"
GOVDELER=("$@")
if [ ${#GOVDELER[@]} -eq 0 ]; then
  GOVDELER=(dji_f330 dji_f450 dji_f550 dji_s1000 dji_s900 foxtech_hover1 hexsoon_edu450 hexsoon_edu650
            hobbyking_q680_v3 holybro_s500_v2 holybro_x500_v2 readytosky_s500 readytosky_zd550 readytosky_zd680
            tarot_650_sport tarot_680pro tarot_690 tarot_fy650_ironman tarot_xs690 zd850_hexa)
fi
AF_DIR="$PX4/build/px4_sitl_default/etc/init.d-posix/airframes"
mkdir -p "$OUT"
for g in "${GOVDELER[@]}"; do
  f=$(ls -t "$AF_DIR"/*_gz_"$g"* 2>/dev/null | head -1)
  if [ -z "$f" ]; then echo "$g: airframe yok, atlandı" | tee -a "$OUT/atlananlar.txt"; continue; fi
  b=$(basename "$f"); id=${b%%_*}; model=${b#*_}
  echo "== $g -> $model ($id)"
  python3 -m dronev_e2e run --px4 "$PX4" --model "$model" --airframe "$id" --out "$OUT/$g" --label "$g" \
    > "$OUT/$g.log" 2>&1
  echo "   çıkış kodu $?"
  sleep 3
done
python3 -m dronev_e2e ozet --matris "$OUT"/*/ > "$OUT/matris.md"
cat "$OUT/matris.md"
