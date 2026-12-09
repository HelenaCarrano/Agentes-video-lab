import React from "react";
import { AbsoluteFill, useCurrentFrame, useVideoConfig } from "remotion";
import { ThreeCanvas } from "@remotion/three";
import { cor } from "../tema";
import { Boneco, linhaPose, Passo, POSES } from "./boneco";
import { CameraDirigida, criaCamera, P, Plano, mix, sobre } from "./camera3d";
import { Mat, MUNDO, Cidade, Luzes, Predio } from "./mundo";
import { Etiqueta, LegendaPalavra } from "./sobreposicoes";
import { arco, criaTempos, prog, sai, v3 } from "./tempos";
import TEMPOS from "./tempos-exemplo.json";

// Exemplo mínimo do estilo "animação 3D de storytelling": um mundo, uma câmera contínua, um personagem com poses,
// um objeto voando em arco, etiqueta presa ao objeto e legenda de uma palavra, TUDO preso às palavras da narração.
// O tempos-exemplo.json é sintético (sem voz). Num projeto, ele vem de ferramentas/narracao-com-tempos.py.

export const FOV = 56;
const T = criaTempos(TEMPOS);
export const DURACAO_ANIMACAO = Math.ceil(T.duracao * 30);
const { cena, palavra } = T;

// MARCOS: cada acontecimento tem nome e é uma palavra (mudou a fala, mudou o tempo, nada se mexe à mão)
const M = {
  voa: palavra(1, "mandar"),
  chega: palavra(1, "consegue"),
  cadeado: palavra(2, "tranca"),
  trava: palavra(2, "cadeado"),
  chave: palavra(2, "chave"),
  nome: palavra(3, "segredo"),
};

const DE = v3(-3.2, 4.6, 0.2); // telhado A
const PARA = v3(3.2, 3.9, 0.2); // telhado B
const ESPIAO = v3(0.2, 3.0, -2.6); // telhado do curioso
const carta = (s: number) => arco(DE, PARA, prog(s, M.voa, M.chega), 2.2);

const PASSOS: Passo[] = [
  { t: -1, pose: POSES.olhar },
  { t: M.cadeado + 0.4, pose: POSES.cocar },
  { t: M.chave, pose: POSES.ombros },
  { t: M.nome + 0.3, pose: POSES.triste },
];

const plano = (n: number, s: number): Plano => {
  switch (n) {
    case 1: {
      const abre = P(0, 7.6, 11.5, 0, 4.0, -0.6);
      const segue = sobre(carta(s), v3(0.8, 1.5, 5.6));
      return mix(abre, segue, prog(s, M.voa - 0.2, M.voa + 0.9));
    }
    case 2:
      return sobre(PARA.clone().add(v3(-0.6, 0.6, -0.6)), v3(-0.9, 1.3, 5.0));
    default:
      return mix(P(1.6, 6.0, 6.4, 2.0, 4.0, -0.4), P(0.4, 8.2, 12.8, 0.4, 3.6, -0.8), prog(s, cena(3).ini, cena(3).fim + 1));
  }
};
const camera = criaCamera(T, plano);

const Carta: React.FC<{ s: number }> = ({ s }) => {
  const v = carta(s);
  return (
    <group position={v} rotation={[0, Math.sin(s * 3) * 0.3, Math.sin(s * 5) * 0.12]}>
      <mesh castShadow>
        <boxGeometry args={[0.7, 0.04, 0.48]} />
        <Mat cor={cor.superficie} />
      </mesh>
      <mesh position={[0, 0.03, 0.05]} rotation={[0, Math.PI / 4, 0]}>
        <boxGeometry args={[0.34, 0.02, 0.34]} />
        <Mat cor={cor.borda} />
      </mesh>
    </group>
  );
};

const Cadeado: React.FC<{ s: number }> = ({ s }) => {
  const cai = prog(s, M.cadeado - 0.2, M.trava, sai);
  if (cai <= 0) return null;
  const pos = PARA.clone().add(v3(0, 0.32 + (1 - cai) * 3, 0.05));
  const fecha = prog(s, M.trava, M.trava + 0.25);
  return (
    <group position={pos} scale={0.7 + 0.08 * Math.sin(prog(s, M.trava, M.trava + 0.4) * Math.PI)}>
      <mesh castShadow>
        <boxGeometry args={[0.44, 0.36, 0.2]} />
        <Mat cor={cor.destaque} />
      </mesh>
      <mesh position={[0, 0.2 + (1 - fecha) * 0.08, 0]}>
        <torusGeometry args={[0.14, 0.035, 8, 16, Math.PI]} />
        <Mat cor={MUNDO.rua} />
      </mesh>
    </group>
  );
};

const Mundo: React.FC = () => {
  const s = useCurrentFrame() / useVideoConfig().fps;
  return (
    <>
      <Luzes />
      <CameraDirigida camera={camera} fov={FOV} />
      <Cidade />
      <Predio x={DE.x} z={0} w={2.6} d={2.4} h={DE.y - 0.16} cor={MUNDO.predios[0]} />
      <Predio x={PARA.x} z={0} w={2.4} d={2.4} h={PARA.y - 0.16} cor={MUNDO.predios[3]} />
      <Predio x={ESPIAO.x} z={ESPIAO.z} w={2.2} d={2.0} h={ESPIAO.y} cor={MUNDO.predios[2]} />
      <Carta s={s} />
      <Cadeado s={s} />
      <group position={ESPIAO.clone().add(v3(0, 0.0, 0.4))} rotation={[0, 0.25, 0]}>
        <Boneco pose={linhaPose(s, PASSOS)} capuz respira={Math.sin(s * 3) * 0.012} />
      </group>
    </>
  );
};

export const ExemploAnimacao: React.FC = () => {
  const { width, height } = useVideoConfig();
  return (
    <AbsoluteFill style={{ background: MUNDO.ceu }}>
      <ThreeCanvas width={width} height={height} shadows flat camera={{ fov: FOV, near: 0.1, far: 500, position: [0, 8, 14] }}>
        <Mundo />
      </ThreeCanvas>
      <Etiqueta texto="ABERTA" ponto={(s) => carta(s).clone().add(v3(0, 0.3, 0))} de={palavra(1, "aberta")} ate={cena(1).fim} camera={camera} fov={FOV} corPonto={cor.alerta} dy={-140} />
      <Etiqueta texto="CURIOSO" ponto={ESPIAO.clone().add(v3(0, 1.7, 0.4))} de={palavra(1, "qualquer")} ate={cena(1).fim} camera={camera} fov={FOV} corPonto={cor.principal} dy={-40} />
      <Etiqueta texto="CRIPTOGRAFIA" ponto={PARA.clone().add(v3(0, 0.9, 0))} de={M.nome - 0.1} ate={cena(3).fim + 1} camera={camera} fov={FOV} dy={-120} grande />
      <LegendaPalavra palavras={T.palavras} chaves={new Set(["cadeado", "chave", "criptografia"])} />
    </AbsoluteFill>
  );
};
