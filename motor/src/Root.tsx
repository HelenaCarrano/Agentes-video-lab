import { Composition } from "remotion";
import { VIDEO } from "./tema";
import { DURACAO_EXEMPLO, Exemplo, ExemploVertical } from "./Exemplo";
import { DURACAO_ANIMACAO, ExemploAnimacao } from "./animacao/ExemploAnimacao";

// Registre aqui cada composição do vídeo. A montagem final é UMA composição que junta as cenas.
export const RemotionRoot: React.FC = () => {
  const base = { fps: VIDEO.fps };
  return (
    <>
      <Composition id="Exemplo" component={Exemplo} durationInFrames={DURACAO_EXEMPLO} width={VIDEO.largura} height={VIDEO.altura} {...base} />
      {/* animação 3D de storytelling (guia/07-animacao.md); renderize com --gl=angle */}
      <Composition id="ExemploAnimacao" component={ExemploAnimacao} durationInFrames={DURACAO_ANIMACAO} width={1080} height={1920} fps={30} />
      <Composition id="ExemploVertical" component={ExemploVertical} durationInFrames={DURACAO_EXEMPLO} width={1080} height={1920} {...base} />
    </>
  );
};
