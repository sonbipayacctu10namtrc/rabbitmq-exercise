#!/bin/bash
# Xóa mọi queue và dữ liệu cũ để làm lại thí nghiệm từ đầu (tắt các subscriber trước).
cd "$(dirname "$0")" || exit 1
for q in q.email q.hoc_phi q.tkb q.thong_ke q.chung; do
  docker exec rabbit rabbitmqctl -q delete_queue "$q" >/dev/null 2>&1
done
rm -rf data
echo "Đã làm sạch"
