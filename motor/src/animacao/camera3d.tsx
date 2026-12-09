import React from "react";
import { interpolate, useCurrentFrame, useVideoConfig } from "remotion";
import { useThree } from "@react-three/fiber";
import * as THREE from "three";
import { clamp, prog, suave, Tempos, v3 } from "./tempos";

// Câmera contínua (plano-sequência): o mundo é um só e a câmera passeia por ele. Cada cena tem um PLANO (posição +
// para onde olha) e a troca de cena é um deslize de 1 s, nunca um corte seco. Dentro de uma cena longa, uma GRUA
// passa por vários pontos numa curva suave (Catmull-Rom), sem parar em cada um.

export type Plano = { pos: THREE.Vector3; alvo: THREE.Vector3 };
export const P = (px: number, py: number, pz: number, ax: number, ay: number, az: number): Plano => ({ pos: v3(px, py, pz), alvo: v3(ax, ay, az) });
export const mix = (a: Plano, b: Plano, p: number): Plano => ({ pos: a.pos.clone().lerp(b.pos, p), alvo: a.alvo.clone().lerp(b.alvo, p) });
/** olhar para `alvo` de um deslocamento `off` (ótimo para seguir um objeto que se move) */
export const sobre = (alvo: THREE.Vector3, off: THREE.Vector3): Plano => ({ pos: alvo.clone().add(off), alvo: alvo.clone() });

export type PontoGrua = { t: number; alvo: THREE.Vector3; dist: number; ang: number };
/** grua: o alvo segue uma curva pelos pontos; distância e ângulo mudam devagar. Mistura linear + curva = não para. */
export const criaGrua = (pontos: PontoGrua[]) => {
  const curva = new THREE.CatmullRomCurve3(
    pontos.map((g) => g.alvo),
    false,
    "centripetal",
  );
  const ts = pontos.map((g) => g.t);
  const idx = pontos.map((_, i) => i);
  return (s: number): Plano => {
    const lin = interpolate(s, ts, idx, clamp);
    const sua = interpolate(s, ts, idx, { ...clamp, easing: suave });
    const u = (lin * 0.55 + sua * 0.45) / Math.max(1, pontos.length - 1);
    const alvo = curva.getPoint(Math.min(1, Math.max(0, u)));
    const dist = interpolate(s, ts, pontos.map((g) => g.dist), { ...clamp, easing: suave });
    const ang = interpolate(s, ts, pontos.map((g) => g.ang), { ...clamp, easing: suave }) + Math.sin(s * 0.35) * 0.03; // respiro de câmera na mão
    return { pos: alvo.clone().add(v3(Math.sin(ang) * dist, 0.35 + dist * 0.07, Math.cos(ang) * dist)), alvo };
  };
};

/**
 * Câmera do filme: `plano(n, s)` diz o plano da cena n no instante s. Na troca de cena, desliza do plano anterior
 * para o novo em `deslize` s. Cenas cortadas (duração zero) não têm plano: o deslize parte da última cena com fala.
 */
export const criaCamera = (tempos: Tempos, plano: (n: number, s: number) => Plano, deslize = 1.0, antes = 0.15) => (s: number): Plano => {
  let n = tempos.cenaAtual(s, antes);
  while (n > 1 && tempos.cortada(n)) n--; // cena cortada no fim: segue no plano da última cena com fala
  let c = plano(n, s);
  if (n > 1) {
    const ini = tempos.cena(n).ini - antes;
    let m = n - 1;
    while (m > 1 && tempos.cortada(m)) m--;
    c = mix(plano(m, s), c, prog(s, ini, ini + deslize));
  }
  return c;
};

/** aplica o plano na câmera do three.js (dentro do <ThreeCanvas>) */
export const CameraDirigida: React.FC<{ camera: (s: number) => Plano; fov: number; tremida?: (s: number) => number }> = ({ camera, fov, tremida }) => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const { camera: cam } = useThree();
  const s = f / fps;
  const c = camera(s);
  const tr = tremida?.(s) ?? 0; // impacto: some em 0,5 s
  cam.position.copy(c.pos).add(v3(Math.sin(s * 70) * tr, Math.cos(s * 53) * tr, 0));
  cam.lookAt(c.alvo);
  const pc = cam as THREE.PerspectiveCamera;
  pc.fov = fov;
  pc.updateProjectionMatrix();
  return null;
};

/** onde um ponto 3D cai na tela (para prender etiquetas 2D a objetos 3D) */
export const projeta = (c: Plano, p: THREE.Vector3, fov: number, w: number, h: number) => {
  const cam = new THREE.PerspectiveCamera(fov, w / h, 0.1, 500);
  cam.position.copy(c.pos);
  cam.lookAt(c.alvo);
  cam.updateMatrixWorld();
  const n = p.clone().project(cam);
  return { x: ((n.x + 1) / 2) * w, y: ((1 - n.y) / 2) * h, frente: n.z < 1 };
};
