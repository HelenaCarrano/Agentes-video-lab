import { Easing, interpolate } from "remotion";
import * as THREE from "three";

// Na animação de storytelling, a VOZ manda: todo movimento é preso a uma palavra da narração.
// O tempos.json vem de ferramentas/narracao-com-tempos.py: uma lista de cenas, cada uma com as palavras e o
// segundo em que cada palavra começa e termina. Trocou uma frase? Gere o JSON de novo e a animação se ajusta sozinha.

export type Palavra = { w: string; ini: number; fim: number };
export type Cena = { cena: number; ini: number; fim: number; texto: string; palavras: Palavra[] };

export const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
/** entra e sai devagar (câmera, objetos que se deslocam) */
export const suave = Easing.bezier(0.45, 0, 0.25, 1);
/** chega rápido e assenta (entradas, etiquetas) */
export const sai = Easing.bezier(0.16, 1, 0.3, 1);

/** progresso 0..1 entre dois instantes (s), com curva */
export const prog = (s: number, a: number, b: number, e = suave) => interpolate(s, [a, b], [0, 1], { ...clamp, easing: e });

const limpa = (w: string) => w.toLowerCase().replace(/[^a-zà-ú0-9-]/gi, "");

/**
 * Lê o tempos.json e devolve as funções que a animação usa.
 * - `cena(n)`: início e fim da cena n (1, 2, 3...).
 * - `palavra(n, "chave", 2)`: segundo em que a 2ª ocorrência de "chave" começa na cena n. Erro se não achar:
 *   melhor quebrar no render do que animar no lugar errado.
 * - Cenas cortadas ficam no JSON com duração zero (ini = fim, sem palavras): os índices não mudam.
 */
export const criaTempos = (lista: Cena[], cauda = 1.2) => {
  const cena = (n: number) => lista[n - 1];
  const palavra = (n: number, p: string, ocorrencia = 1) => {
    let k = 0;
    for (const w of cena(n).palavras) if (limpa(w.w) === limpa(p) && ++k === ocorrencia) return w.ini;
    throw new Error(`palavra não encontrada: cena ${n} "${p}"`);
  };
  const cortada = (n: number) => cena(n).fim <= cena(n).ini;
  const cenaAtual = (s: number, antes = 0.2) => {
    let i = 0;
    for (let k = 0; k < lista.length; k++) if (s >= lista[k].ini - antes) i = k;
    return i + 1;
  };
  const duracao = lista[lista.length - 1].fim + cauda;
  const palavras = lista.flatMap((c) => c.palavras);
  return { cenas: lista, cena, palavra, cortada, cenaAtual, duracao, palavras };
};
export type Tempos = ReturnType<typeof criaTempos>;

export const v3 = (x: number, y: number, z: number) => new THREE.Vector3(x, y, z);

/** ponto num arco entre `de` e `para` (objetos voando nunca andam em linha reta) */
export const arco = (de: THREE.Vector3, para: THREE.Vector3, p: number, alto: number) => {
  const v = de.clone().lerp(para, p);
  v.y += Math.sin(p * Math.PI) * alto;
  return v;
};
