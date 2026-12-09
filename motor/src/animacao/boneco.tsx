import React from "react";
import * as THREE from "three";
import { prog, v3 } from "./tempos";
import { Mat, MUNDO } from "./mundo";

// Boneco de brinquedo com ombros de verdade. Cada braço aponta do OMBRO até a MÃO (um alvo no espaço do boneco) e
// estica até BRACO: assim a mão alcança o binóculo, o teclado ou a cabeça sem o braço sair do corpo.
// (Braço que só gira no ombro com ângulo fixo foi o primeiro bug visível: atravessava o corpo e os objetos.)

const BRACO = 0.42;
const OMBRO = { e: v3(-0.27, 0.8, 0), d: v3(0.27, 0.8, 0) };
export const CABECA = 1.13;

const Braco: React.FC<{ ombro: THREE.Vector3; mao: THREE.Vector3; manga: string }> = ({ ombro, mao, manga }) => {
  const dir = mao.clone().sub(ombro);
  const dist = Math.min(BRACO, dir.length());
  dir.normalize();
  const q = new THREE.Quaternion().setFromUnitVectors(v3(0, -1, 0), dir);
  return (
    <group position={ombro} quaternion={q}>
      <mesh position={[0, -dist / 2, 0]} castShadow>
        <capsuleGeometry args={[0.065, Math.max(0.05, dist - 0.13), 4, 8]} />
        <Mat cor={manga} />
      </mesh>
      <mesh position={[0, -dist, 0]} castShadow>
        <sphereGeometry args={[0.07, 10, 8]} />
        <Mat cor={MUNDO.pele} />
      </mesh>
    </group>
  );
};

export type Pose = {
  maoE: THREE.Vector3;
  maoD: THREE.Vector3;
  cabeca?: number; // inclinação (rad), + = olhando para baixo
  boca?: number; // 0 reta, 1 "o" (surpresa)
};

/** poses-chave (princípio "pose a pose"): o meio é feito por `mistura`. Crie as suas no projeto. */
export const POSES = {
  neutro: { maoE: v3(-0.3, 0.42, 0.05), maoD: v3(0.3, 0.42, 0.05) },
  olhar: { maoE: v3(-0.09, CABECA - 0.04, 0.3), maoD: v3(0.09, CABECA - 0.04, 0.3) }, // binóculo / mãos no rosto
  cocar: { maoE: v3(-0.32, 0.42, 0.1), maoD: v3(0.24, CABECA + 0.12, 0.08), boca: 1 },
  digitar: { maoE: v3(-0.15, 0.62, 0.38), maoD: v3(0.15, 0.62, 0.38), cabeca: 0.25 },
  comemorar: { maoE: v3(-0.36, 1.48, 0.05), maoD: v3(0.36, 1.48, 0.05), boca: 1 },
  carregar: { maoE: v3(-0.17, 0.74, 0.36), maoD: v3(0.17, 0.74, 0.36) },
  apontar: { maoE: v3(-0.3, 0.45, 0.05), maoD: v3(0.22, 1.35, 0.38), cabeca: -0.35 },
  ombros: { maoE: v3(-0.44, 0.92, 0.18), maoD: v3(0.44, 0.92, 0.18), boca: 1 },
  triste: { maoE: v3(-0.26, 0.36, 0.06), maoD: v3(0.26, 0.36, 0.06), cabeca: 0.45 },
} satisfies Record<string, Pose>;

export const mistura = (a: Pose, b: Pose, p: number): Pose => ({
  maoE: a.maoE.clone().lerp(b.maoE, p),
  maoD: a.maoD.clone().lerp(b.maoD, p),
  cabeca: (a.cabeca ?? 0) * (1 - p) + (b.cabeca ?? 0) * p,
  boca: (a.boca ?? 0) * (1 - p) + (b.boca ?? 0) * p,
});

/** linha do tempo de poses: cada passo começa num instante (de preferência uma palavra) e leva `troca` s para chegar */
export type Passo = { t: number; pose: Pose };
export const linhaPose = (s: number, passos: Passo[], troca = 0.35) => {
  let i = 0;
  for (let k = 0; k < passos.length; k++) if (s >= passos[k].t) i = k;
  const cur = passos[i];
  const ant = passos[Math.max(0, i - 1)];
  const p = i === 0 ? 1 : prog(s, cur.t, cur.t + troca);
  return mistura(ant.pose, cur.pose, p);
};

export const Boneco: React.FC<{
  pose: Pose;
  roupa?: string;
  calca?: string;
  capuz?: boolean;
  cabelo?: string;
  passo?: number; // fase do passo: aumente com o tempo para andar
  respira?: number; // ex.: Math.sin(s * 3) * 0.012 (ninguém fica parado de verdade)
  children?: React.ReactNode; // coisas presas ao corpo (binóculo, caixa), em coordenadas do boneco
}> = ({ pose, roupa = MUNDO.roupa, calca = MUNDO.calca, capuz = false, cabelo = MUNDO.cabelo, passo = 0, respira = 0, children }) => {
  const perna = Math.sin(passo) * 0.35;
  const sobe = Math.abs(Math.sin(passo)) * 0.03;
  return (
    <group position={[0, sobe, 0]}>
      <mesh position={[0, 0.48 + respira, 0]} castShadow>
        <capsuleGeometry args={[0.26, 0.38, 4, 12]} />
        <Mat cor={roupa} />
      </mesh>
      {[-0.11, 0.11].map((x, i) => (
        <group key={x} position={[x, 0.27, 0]} rotation={[(i ? -1 : 1) * perna, 0, 0]}>
          <mesh position={[0, -0.15, 0]} castShadow>
            <cylinderGeometry args={[0.08, 0.08, 0.3, 8]} />
            <Mat cor={calca} />
          </mesh>
        </group>
      ))}
      <group position={[0, CABECA + respira, 0]} rotation={[pose.cabeca ?? 0, 0, 0]}>
        <mesh castShadow>
          <sphereGeometry args={[0.23, 18, 14]} />
          <Mat cor={MUNDO.pele} />
        </mesh>
        <mesh position={[0, capuz ? 0.02 : 0.06, -0.03]} rotation={[capuz ? -0.5 : -0.35, 0, 0]}>
          <sphereGeometry args={[capuz ? 0.265 : 0.245, 18, 14, 0, Math.PI * 2, 0, Math.PI * (capuz ? 0.58 : 0.45)]} />
          <meshStandardMaterial color={capuz ? roupa : cabelo} roughness={0.9} flatShading side={THREE.DoubleSide} />
        </mesh>
        {[-0.075, 0.075].map((x) => (
          <mesh key={x} position={[x, 0.0, 0.205]}>
            <sphereGeometry args={[0.028, 8, 6]} />
            <Mat cor={MUNDO.olho} />
          </mesh>
        ))}
        <mesh position={[0, -0.1, 0.21]} scale={[1 - (pose.boca ?? 0) * 0.4, 0.4 + (pose.boca ?? 0) * 0.8, 1]}>
          <sphereGeometry args={[0.03, 8, 6]} />
          <Mat cor={MUNDO.boca} />
        </mesh>
      </group>
      {children}
      <Braco ombro={OMBRO.e} mao={pose.maoE} manga={roupa} />
      <Braco ombro={OMBRO.d} mao={pose.maoD} manga={roupa} />
    </group>
  );
};
