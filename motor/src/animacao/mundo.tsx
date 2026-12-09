import React, { useMemo } from "react";
import { random } from "remotion";
import * as THREE from "three";
import marca from "../marca.json";

// Mundo de brinquedo low-poly: caixas, esferas e cilindros com cores chapadas (flatShading), céu claro, sombra suave.
// É o estilo dos reels 3D explicativos: tudo feito em código, sem gerador de vídeo e sem crédito.
// Cores em marca.json → "mundo". Nenhuma cor fixa aqui.

export const MUNDO = marca.mundo;

/** material padrão do mundo: fosco, sem metal, facetado */
export const Mat: React.FC<{ cor: string; emissivo?: string; brilho?: number; opacidade?: number }> = ({ cor, emissivo, brilho = 0, opacidade = 1 }) => (
  <meshStandardMaterial
    color={cor}
    roughness={0.85}
    metalness={0}
    flatShading
    emissive={emissivo ?? "#000000"}
    emissiveIntensity={brilho}
    transparent={opacidade < 1}
    opacity={opacidade}
    depthWrite={opacidade > 0.6}
  />
);

/** textura desenhada num canvas (placas, letreiros, números em objetos). Texto de verdade, nunca da IA. */
export const useTextura = (desenha: (g: CanvasRenderingContext2D, w: number, h: number) => void, w = 512, h = 256) =>
  useMemo(() => {
    const c = document.createElement("canvas");
    c.width = w;
    c.height = h;
    desenha(c.getContext("2d")!, w, h);
    const t = new THREE.CanvasTexture(c);
    t.colorSpace = THREE.SRGBColorSpace;
    t.anisotropy = 4;
    return t;
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

export const Predio: React.FC<{ x: number; z: number; w: number; d: number; h: number; cor: string; janelas?: boolean; topo?: string }> = ({
  x,
  z,
  w,
  d,
  h,
  cor,
  janelas = true,
  topo,
}) => {
  const linhas = Math.max(1, Math.floor((h - 0.6) / 0.9));
  const cols = Math.max(1, Math.floor(w / 0.8));
  return (
    <group position={[x, 0, z]}>
      <mesh position={[0, h / 2, 0]} castShadow receiveShadow>
        <boxGeometry args={[w, h, d]} />
        <Mat cor={cor} />
      </mesh>
      <mesh position={[0, h + 0.08, 0]} castShadow receiveShadow>
        <boxGeometry args={[w + 0.12, 0.16, d + 0.12]} />
        <Mat cor={topo ?? marca.cores.branco} />
      </mesh>
      {janelas &&
        Array.from({ length: linhas }, (_, i) =>
          Array.from({ length: cols }, (_, j) => (
            <mesh key={`${i}-${j}`} position={[-w / 2 + (j + 0.5) * (w / cols), 0.9 + i * 0.9, d / 2 + 0.011]}>
              <planeGeometry args={[(w / cols) * 0.42, 0.42]} />
              {/* random() do Remotion: o mesmo em todo quadro (Math.random piscaria) */}
              <meshStandardMaterial color={MUNDO.janela} roughness={0.3} emissive={MUNDO.janela} emissiveIntensity={random(`j${x}${z}${i}${j}`) > 0.7 ? 0.35 : 0} />
            </mesh>
          )),
        )}
    </group>
  );
};

export const Arvore: React.FC<{ x: number; z: number; s?: number }> = ({ x, z, s = 1 }) => (
  <group position={[x, 0, z]} scale={s}>
    <mesh position={[0, 0.35, 0]} castShadow>
      <cylinderGeometry args={[0.08, 0.1, 0.7, 6]} />
      <Mat cor={MUNDO.tronco} />
    </mesh>
    <mesh position={[0, 1.05, 0]} castShadow>
      <icosahedronGeometry args={[0.55, 0]} />
      <Mat cor={MUNDO.arvore} />
    </mesh>
  </group>
);

const SEMPRE = () => true;

/** chão, uma rua e uma fileira de prédios de fundo (sementes fixas: a cidade é a mesma em todo quadro) */
export const Cidade: React.FC<{ livre?: (x: number, z: number) => boolean }> = ({ livre = SEMPRE }) => {
  const fundo = useMemo(
    () =>
      Array.from({ length: 64 }, (_, i) => {
        const x = -30 + (i % 16) * 4.6 + (random(`cx${i}`) - 0.5) * 1.2;
        const z = -12 - Math.floor(i / 16) * 5 + (random(`cz${i}`) - 0.5);
        return { x, z, w: 2 + random(`cw${i}`) * 1.6, d: 2 + random(`cd${i}`) * 1.5, h: 2 + random(`ch${i}`) * 9, cor: MUNDO.predios[i % MUNDO.predios.length] };
      }).filter((p) => livre(p.x, p.z)),
    [livre],
  );
  return (
    <group>
      <mesh rotation={[-Math.PI / 2, 0, 0]} receiveShadow>
        <planeGeometry args={[400, 400]} />
        <Mat cor={MUNDO.chao} />
      </mesh>
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, 0.01, 4.2]} receiveShadow>
        <planeGeometry args={[400, 3]} />
        <Mat cor={MUNDO.rua} />
      </mesh>
      {Array.from({ length: 40 }, (_, i) => (
        <mesh key={i} rotation={[-Math.PI / 2, 0, 0]} position={[-30 + i * 2, 0.02, 4.2]}>
          <planeGeometry args={[0.9, 0.12]} />
          <meshStandardMaterial color={marca.cores.branco} />
        </mesh>
      ))}
      {fundo.map((p, i) => (
        <Predio key={i} {...p} janelas={p.h > 4} />
      ))}
      {[-8, -3, 2.8, 7.5, 12.5, -12.5].map((x, i) => (
        <Arvore key={i} x={x} z={2.6 + (i % 2) * 0.4} s={0.8 + random(`a${i}`) * 0.4} />
      ))}
    </group>
  );
};

/** céu, névoa (esconde o fim do mundo) e luz de dia com sombra. A sombra precisa cobrir só a área filmada. */
export const Luzes: React.FC<{ area?: number }> = ({ area = 28 }) => (
  <>
    <color attach="background" args={[MUNDO.ceu]} />
    <fog attach="fog" args={[MUNDO.nevoa, 32, 85]} />
    <hemisphereLight args={[marca.cores.branco, MUNDO.rua, 1.6]} />
    <directionalLight
      position={[8, 18, 12]}
      intensity={2.6}
      castShadow
      shadow-mapSize-width={2048}
      shadow-mapSize-height={2048}
      shadow-camera-left={-area}
      shadow-camera-right={area}
      shadow-camera-top={area * 0.8}
      shadow-camera-bottom={-area * 0.8}
      shadow-bias={-0.0004}
    />
  </>
);
