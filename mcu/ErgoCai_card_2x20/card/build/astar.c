/* Grid A* for route22.py: layers x cells x 9 direction states (8 directions + "just arrived by via / start").
 * cost[l*NC + c]  < 0: blocked; else the cost of one unit step into cell c on layer l (includes congestion).
 * vcost[c]        < 0: no via; else the cost of a via at c (through all layers).
 * src/dst[l*NC+c] start / goal cells. Window [i0,i1) x [j0,j1).
 * Turns of 135 and 180 degrees are not allowed; 45 costs bend45, 90 costs bend90. No via right after a via.
 * Returns the number of path entries (l*NC + c) written to out (start first), 0 if no path, -1 if out is too small.
 * Build: gcc -O2 -shared -fPIC -o astar.so astar.c -lm
 */
#include <math.h>
#include <stdint.h>
#include <stdlib.h>
#include <string.h>

typedef struct { float f; int s; } HE;
static HE *heap = 0;
static long hn = 0, hcap = 0;

static void hpush(float f, int s) {
  if (hn == hcap) { hcap = hcap ? hcap * 2 : (1 << 16); heap = realloc(heap, hcap * sizeof(HE)); }
  long i = hn++;
  while (i > 0) { long p = (i - 1) / 2; if (heap[p].f <= f) break; heap[i] = heap[p]; i = p; }
  heap[i].f = f; heap[i].s = s;
}
static HE hpop(void) {
  HE top = heap[0], last = heap[--hn];
  long i = 0;
  for (;;) {
    long l = 2 * i + 1; if (l >= hn) break;
    long r = l + 1, m = (r < hn && heap[r].f < heap[l].f) ? r : l;
    if (heap[m].f >= last.f) break;
    heap[i] = heap[m]; i = m;
  }
  heap[i] = last;
  return top;
}

static const int DI[8] = {1, 1, 0, -1, -1, -1, 0, 1};
static const int DJ[8] = {0, 1, 1, 1, 0, -1, -1, -1};
static float *g = 0; static int *par = 0; static long gcap = 0;

int astar(int NL, int NX, int NY, const float *cost, const float *vcost, float bend45, float bend90, float hmin,
          const uint8_t *src, const uint8_t *dst, int i0, int j0, int i1, int j1, int *out, int maxout) {
  int NC = NX * NY, wx = i1 - i0, wy = j1 - j0;
  long NS = (long)NL * wx * wy * 9;
  if (NS > gcap) { free(g); free(par); g = malloc(NS * sizeof(float)); par = malloc(NS * sizeof(int)); gcap = NS; }
  for (long k = 0; k < NS; k++) g[k] = 1e30f;
  hn = 0;
  int tx0 = 1 << 30, tx1 = -1, ty0 = 1 << 30, ty1 = -1;
  for (int l = 0; l < NL; l++)
    for (int j = j0; j < j1; j++)
      for (int i = i0; i < i1; i++)
        if (dst[(long)l * NC + j * NX + i]) {
          if (i < tx0) tx0 = i; if (i > tx1) tx1 = i; if (j < ty0) ty0 = j; if (j > ty1) ty1 = j;
        }
  if (tx1 < 0) return 0;
#define SIDX(l, i, j, d) (((((long)(l) * wy + ((j) - j0)) * wx + ((i) - i0)) * 9) + (d))
#define HEUR(i, j) ({ int dx_ = tx0 - (i); if ((i) - tx1 > dx_) dx_ = (i) - tx1; if (dx_ < 0) dx_ = 0; \
                      int dy_ = ty0 - (j); if ((j) - ty1 > dy_) dy_ = (j) - ty1; if (dy_ < 0) dy_ = 0; \
                      int mx_ = dx_ > dy_ ? dx_ : dy_, mn_ = dx_ > dy_ ? dy_ : dx_; \
                      ((float)(mx_ - mn_) + 1.41421356f * (float)mn_) * hmin; })
  for (int l = 0; l < NL; l++)
    for (int j = j0; j < j1; j++)
      for (int i = i0; i < i1; i++) {
        long c = (long)l * NC + j * NX + i;
        if (src[c] && cost[c] >= 0) {
          long s = SIDX(l, i, j, 8);
          g[s] = 0; par[s] = -1;
          hpush(HEUR(i, j), (int)s);
        }
      }
  while (hn > 0) {
    HE e = hpop();
    long s = e.s;
    int d = s % 9; long r = s / 9;
    int ii = r % wx + i0; r /= wx;
    int jj = r % wy + j0; int l = r / wy;
    float gs = g[s];
    if (e.f - HEUR(ii, jj) > gs + 1e-3f) continue;  /* stale */
    long c = (long)l * NC + jj * NX + ii;
    if (dst[c] && par[s] != -1) {
      int n = 0; long t = s;
      while (t != -1) { n++; t = par[t]; }
      if (n > maxout) return -1;
      t = s;
      for (int k = n - 1; k >= 0; k--) {
        long rr = t / 9; int ti = rr % wx + i0; rr /= wx; int tj = rr % wy + j0; int tl = rr / wy;
        out[k] = tl * NC + tj * NX + ti;
        t = par[t];
      }
      return n;
    }
    for (int nd = 0; nd < 8; nd++) {
      float bc = 0;
      if (d != 8) {
        int turn = (nd - d) & 7;
        if (turn == 3 || turn == 4 || turn == 5) continue;
        bc = turn == 0 ? 0 : ((turn == 1 || turn == 7) ? bend45 : bend90);
      }
      int ni = ii + DI[nd], nj = jj + DJ[nd];
      if (ni < i0 || ni >= i1 || nj < j0 || nj >= j1) continue;
      long nc = (long)l * NC + nj * NX + ni;
      float cc = cost[nc];
      if (cc < 0) continue;
      float ng = gs + ((nd & 1) ? 1.41421356f : 1.0f) * cc + bc;
      long ns = SIDX(l, ni, nj, nd);
      if (ng < g[ns] - 1e-4f) { g[ns] = ng; par[ns] = (int)s; hpush(ng + HEUR(ni, nj), (int)ns); }
    }
    if (d != 8) {
      float vc = vcost[jj * NX + ii];
      if (vc >= 0) {
        for (int nl = 0; nl < NL; nl++) {
          if (nl == l) continue;
          long nc = (long)nl * NC + jj * NX + ii;
          if (cost[nc] < 0) continue;
          float ng = gs + vc;
          long ns = SIDX(nl, ii, jj, 8);
          if (ng < g[ns] - 1e-4f) { g[ns] = ng; par[ns] = (int)s; hpush(ng + HEUR(ii, jj), (int)ns); }
        }
      }
    }
  }
  return 0;
}
