/* Gera vetores de teste em hex para validação cruzada com gateway/orla_proto.py */
#include "orla_proto.h"
#include <stdio.h>

int main(void)
{
    orla_meas_t m = {0};
    m.t_unix = 1798243200u;
    m.mask = (1u << ORLA_M_TEMP_WATER) | (1u << ORLA_M_PRESSURE) | (1u << ORLA_M_VBAT);
    m.temp_water_c100 = 1423; m.pressure_mbar = 1532; m.vbat_mv = 3600;
    orla_frame_t f = {0};
    f.type = ORLA_T_DATA; f.src = 3; f.dst = ORLA_ADDR_GATEWAY; f.seq = 42;
    int n = orla_meas_encode(&m, f.payload, sizeof f.payload);
    if (n < 0) return 1;
    f.len = (uint8_t)n;
    uint8_t buf[ORLA_MAX_FRAME];
    int k = orla_frame_encode(&f, buf, sizeof buf);
    if (k < 0) return 1;
    for (int i = 0; i < k; i++) printf("%02x", buf[i]);
    printf("\n");
    return 0;
}
