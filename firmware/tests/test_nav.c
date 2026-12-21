/* Testes unitários do controlador de navegação P02.1 */
#include "orla_nav.h"
#include <math.h>
#include <stdio.h>

static int fails = 0, checks = 0;
#define CHECK(c) do { checks++; if (!(c)) { fails++; printf("FALHA %s:%d: %s\n", __FILE__, __LINE__, #c); } } while (0)
#define NEAR(a, b) (fabsf((a) - (b)) < 1e-4f)

int main(void)
{
    float l, r;
    orla_nav_mix(0.5f, 0.1f, &l, &r);
    CHECK(NEAR(l, 0.4f) && NEAR(r, 0.6f));              /* r > 0: direito mais forte → guinada positiva */
    orla_nav_mix(1.0f, 0.3f, &l, &r);
    CHECK(NEAR(r, 1.0f) && NEAR(r - l, 0.6f));           /* saturação preserva o diferencial */
    orla_nav_mix(0.0f, -0.2f, &l, &r);
    CHECK(NEAR(l, 0.2f) && NEAR(r, -0.2f));              /* rotação no lugar, reversível */
    CHECK(NEAR(orla_wrap_pi(3.5f * 3.14159265f), -0.5f * 3.14159265f));

    orla_nav_cfg_t c;
    orla_nav_default_cfg(&c);
    orla_nav_t n;
    orla_nav_init(&n, &c, 0, 0);
    orla_nav_goto_area(&n, 100, 0);
    for (int i = 0; i < 20; i++) orla_nav_step(&n, 0.5f, 0, 0, 0, 0.0f, 1.0f, false);
    CHECK(n.mode == NAV_TRANSIT && NEAR(n.left, c.u_cruise) && NEAR(n.left, n.right));   /* alinhado: avanço simétrico */

    orla_nav_init(&n, &c, 0, 0);
    orla_nav_goto_area(&n, 0, 100);                      /* alvo a 90°: roda no lugar */
    for (int i = 0; i < 20; i++) orla_nav_step(&n, 0.5f, 0, 0, 0, 0.0f, 1.0f, false);
    CHECK(n.right > 0 && n.left < 0 && NEAR(n.left, -n.right));
    /* o termo de taxa trava a rotação: com o rumo a girar depressa no sentido certo, o diferencial inverte */
    orla_nav_step(&n, 0.5f, 0, 0, 0, 3.0f, 1.0f, false);
    CHECK(n.right < n.left);

    /* chega à área → deriva, motores desligam por rampa */
    orla_nav_goto_area(&n, 0, 5);
    for (int i = 0; i < 20; i++) orla_nav_step(&n, 0.5f, 0, 0, 0, 0.0f, 1.0f, false);
    CHECK(n.mode == NAV_DRIFT && n.left == 0.0f && n.right == 0.0f);

    /* sai do raio exterior → correção */
    orla_nav_step(&n, 0.5f, 0, -30, 1.5708f, 0.0f, 1.0f, false);
    CHECK(n.mode == NAV_CORRECT);
    /* janela silenciosa dentro de r_hard → volta a derivar e só mede após assentamento */
    orla_nav_request_quiet(&n, true);
    for (int i = 0; i < 10; i++) orla_nav_step(&n, 0.5f, 0, -30, 1.5708f, 0.0f, 1.0f, false);
    CHECK(n.mode == NAV_DRIFT);
    CHECK(!n.acq_ready);
    for (int i = 0; i < 130; i++) orla_nav_step(&n, 0.5f, 0, -30, 1.5708f, 0.0f, 1.0f, false);
    CHECK(n.acq_ready);
    /* além de r_hard a segurança da posição prevalece */
    orla_nav_step(&n, 0.5f, 0, -45, 1.5708f, 0.0f, 1.0f, false);
    CHECK(n.mode == NAV_CORRECT && n.quiet_overrides == 1);
    /* histerese: mesmo voltando para dentro de r_hard, completa a correção até r_in (sem oscilar no limite) */
    for (int i = 0; i < 5; i++) orla_nav_step(&n, 0.5f, 0, -35, 1.5708f, 0.0f, 1.0f, false);
    CHECK(n.mode == NAV_CORRECT && n.quiet_overrides == 1);
    orla_nav_request_quiet(&n, false);

    /* bateria abaixo da reserva → regresso ao ponto de recolha; falha → SAFE com corte imediato */
    orla_nav_step(&n, 0.5f, 0, -45, 1.5708f, 0.0f, 0.2f, false);
    CHECK(n.mode == NAV_RETURN_HOME);
    for (int i = 0; i < 10; i++) orla_nav_step(&n, 0.5f, 0, -45, 1.5708f, 0.0f, 0.2f, false);
    orla_nav_step(&n, 0.5f, 0, -45, 1.5708f, 0.0f, 0.2f, true);
    CHECK(n.mode == NAV_SAFE && n.left == 0.0f && n.right == 0.0f);

    printf("%d verificações, %d falhas\n", checks, fails);
    return fails ? 1 : 0;
}
