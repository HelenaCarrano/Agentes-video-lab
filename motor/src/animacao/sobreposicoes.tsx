import React from "react";
import { interpolate, useCurrentFrame, useVideoConfig } from "remotion";
import * as THREE from "three";
import { cor, fonte } from "../tema";
import { Plano, projeta } from "./camera3d";
import { clamp, Palavra, prog, sai } from "./tempos";

// O que fica POR CIMA do 3D, em 2D: etiquetas presas a objetos, legenda de uma palavra e entradas da cartela.
// Texto sempre em código (nítido, revisável, traduzível); nunca dentro de imagem ou vídeo de IA.

/** pílula com o nome técnico, presa a um ponto 3D ("Esse é o [nome]" vira etiqueta no objeto) */
export const Etiqueta: React.FC<{
  texto: string;
  ponto: THREE.Vector3 | ((s: number) => THREE.Vector3); // função = segue um objeto que se move
  de: number;
  ate: number;
  camera: (s: number) => Plano;
  fov: number;
  corPonto?: string;
  dy?: number;
  grande?: boolean;
  faixa?: [number, number]; // y mínimo e máximo na tela: fora da legenda e da interface do app
}> = ({ texto, ponto, de, ate: ateBruto, camera, fov, corPonto = cor.destaque, dy = -90, grande, faixa = [260, 1180] }) => {
  const f = useCurrentFrame();
  const { fps, width, height } = useVideoConfig();
  const s = f / fps;
  const ate = Math.max(ateBruto, de + 0.6); // nada fica menos de 0,6 s: ninguém lê
  if (s < de || s > ate + 0.3) return null;
  const e = interpolate(s, [de, de + 0.25, ate, ate + 0.3], [0, 1, 1, 0], clamp);
  const p = projeta(camera(s), typeof ponto === "function" ? ponto(s) : ponto, fov, width, height);
  if (!p.frente) return null;
  const margem = 60 + texto.length * (grande ? 13 : 10); // a pílula inteira dentro da tela
  const x = Math.min(width - margem, Math.max(margem, p.x));
  const y = Math.min(faixa[1], Math.max(faixa[0], p.y + dy));
  return (
    <div style={{ position: "absolute", left: x, top: y, transform: `translate(-50%, -50%) scale(${0.7 + e * 0.3})`, opacity: e }}>
      <div
        style={{
          display: "flex",
          alignItems: "center",
          gap: 10,
          background: cor.superficie,
          borderRadius: 999,
          padding: grande ? "14px 28px 14px 20px" : "10px 20px 10px 14px",
          boxShadow: "0 6px 20px rgba(0,0,0,0.18)",
          border: `2px solid ${corPonto}`,
        }}
      >
        <div style={{ width: grande ? 18 : 14, height: grande ? 18 : 14, borderRadius: 9, background: corPonto }} />
        <div style={{ fontFamily: fonte, fontWeight: 600, fontSize: grande ? 34 : 26, letterSpacing: "0.1em", color: cor.texto, whiteSpace: "nowrap" }}>{texto}</div>
      </div>
    </div>
  );
};

/**
 * Legenda de UMA palavra por vez, grande, no meio-baixo da tela, entrando com um pulinho. Palavras-chave na cor de
 * destaque. `mostra` corrige grafias que só existem para a voz pronunciar certo (ex.: acento forçado).
 */
export const LegendaPalavra: React.FC<{ palavras: Palavra[]; chaves?: Set<string>; mostra?: (w: string) => string; topo?: number }> = ({
  palavras,
  chaves = new Set(),
  mostra = (w) => w,
  topo = 1330,
}) => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const s = f / fps;
  let atual: Palavra | undefined;
  for (const p of palavras) if (p.ini - 0.05 <= s) atual = p;
  if (!atual || s - atual.fim > 0.5) return null;
  const e = interpolate(s - atual.ini, [-0.05, 0.06], [0.82, 1], clamp);
  const w = mostra(atual.w.replace(/[.,?:!;]/g, ""));
  const chave = chaves.has(w.toLowerCase());
  const contorno = cor.principalProfundo;
  return (
    <div style={{ position: "absolute", left: 0, right: 0, top: topo, display: "flex", justifyContent: "center" }}>
      <div
        style={{
          fontFamily: fonte,
          fontWeight: 800,
          fontSize: w.length > 11 ? 84 : 104,
          letterSpacing: "-0.02em",
          color: chave ? cor.destaqueNoEscuro : cor.branco,
          transform: `scale(${e})`,
          textShadow: `5px 5px 0 ${contorno}, -3px -3px 0 ${contorno}, 3px -3px 0 ${contorno}, -3px 3px 0 ${contorno}, 3px 3px 0 ${contorno}, 0 10px 30px rgba(0,0,0,0.35)`,
        }}
      >
        {w.charAt(0).toUpperCase() + w.slice(1)}
      </div>
    </div>
  );
};

/** entrada da cartela: sobe, aparece e desfoca para nítido. Encadeie com `de` escalonado (0,12 s entre itens). */
export const Sobe: React.FC<{ de: number; children: React.ReactNode; style?: React.CSSProperties }> = ({ de, children, style }) => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const e = prog(f / fps, de, de + 0.6, sai);
  return <div style={{ opacity: e, transform: `translateY(${(1 - e) * 28}px)`, filter: `blur(${(1 - e) * 8}px)`, ...style }}>{children}</div>;
};
