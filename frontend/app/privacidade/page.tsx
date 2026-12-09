import type { Metadata } from "next";
import Link from "next/link";

const UPDATED = "9 de dezembro de 2026";
const CONTACT = "rtsarakaki@gmail.com";
const SITE = "https://blindly-ranked.ricardoarakaki.com/";

export const metadata: Metadata = {
  title: "Política de privacidade",
  description:
    "Como o Blindly Ranked trata acesso, o placar salvo no navegador, clipes do YouTube, medição de audiência e anúncios.",
  alternates: { canonical: "/privacidade" },
};

export default function PrivacyPage() {
  return (
    <div className="legal-screen">
      <main className="legal-page">
        <header className="legal-mast">
          <p className="brand-mark">Blindly Ranked</p>
          <Link href="/">Voltar ao jogo</Link>
        </header>
        <h1>Política de privacidade</h1>
        <p className="legal-updated">Última atualização: {UPDATED}.</p>
        <p>
          O{" "}
          <a href={SITE} rel="noopener noreferrer">
            Blindly Ranked
          </a>{" "}
          é um jogo de ranking às cegas publicado em{" "}
          <a href={SITE} rel="noopener noreferrer">
            blindly-ranked.ricardoarakaki.com
          </a>
          . Esta página explica quais dados circulam quando você joga, quem
          responde por eles e como pedir acesso ou exclusão.
        </p>

        <h2>Responsável</h2>
        <p>
          O responsável pelo tratamento é Ricardo Arakaki, operador deste site.
          Pedidos sobre os seus dados vão para{" "}
          <a href={`mailto:${CONTACT}`}>{CONTACT}</a>.
        </p>

        <h2>O que a partida guarda</h2>
        <p>
          Não há cadastro, login nem perfil. A rodada em andamento — categoria,
          ordem dos cards e o resultado da vez — fica só na memória do
          navegador e some ao recarregar ou fechar a aba.
        </p>
        <p>
          O recorde de cada item fica neste navegador, no armazenamento local
          (localStorage). Para cada métrica já jogada e, no futebol, para cada
          posição, o site guarda só a maior nota: pontos, acertos, tamanho do
          ranking e tempo daquela tentativa. Uma partida menor não soma nem
          substitui esse recorde. A média da categoria no menu é a média
          desses recordes, não a soma das partidas. Esse placar não é enviado
          a um servidor próprio e não identifica quem está jogando. Apagar os
          dados do site neste navegador zera o placar. O jogo não grava cookie
          para lembrar de você.
        </p>

        <h2>Hospedagem</h2>
        <p>
          O site é publicado na Vercel. O provedor registra dados técnicos do
          acesso — endereço IP, data e hora, endereço pedido e navegador —
          para manter o site no ar, proteger contra abuso e diagnosticar
          falha. Esses registros não montam um perfil dentro do jogo. A
          política da Vercel está em{" "}
          <a
            href="https://vercel.com/legal/privacy-policy"
            rel="noopener noreferrer"
            target="_blank"
          >
            vercel.com/legal/privacy-policy
          </a>
          .
        </p>

        <h2>Clipes do YouTube</h2>
        <p>
          Na categoria de músicas, o clipe abre um player do YouTube. Ao
          carregar esse player, o Google pode receber dados do navegador e
          gravar cookies, conforme a{" "}
          <a
            href="https://policies.google.com/privacy"
            rel="noopener noreferrer"
            target="_blank"
          >
            política de privacidade do Google
          </a>
          .
        </p>

        <h2>Medição de audiência</h2>
        <p>
          O site passará a usar o Google Analytics 4 para contar visitas,
          tipo de aparelho e eventos da partida (categoria escolhida e
          conclusão do ranking). O Google pode usar cookies para distinguir
          uma visita da outra. O script só entra no ar depois do cadastro da
          propriedade; até lá ele não é carregado.
        </p>

        <h2>Anúncios</h2>
        <p>
          O site passará a exibir anúncios do Google AdSense para sustentar o
          jogo. O Google pode usar cookies para medir exibição e, conforme as
          configurações da sua Conta Google, escolher o anúncio. Nenhum
          anúncio é carregado até a conta ser aprovada e o script publicado.
        </p>
        <p>
          Dá para ajustar anúncios personalizados em{" "}
          <a
            href="https://adssettings.google.com"
            rel="noopener noreferrer"
            target="_blank"
          >
            adssettings.google.com
          </a>{" "}
          e ler como o Google usa dados de sites que usam os serviços dele em{" "}
          <a
            href="https://policies.google.com/technologies/partner-sites"
            rel="noopener noreferrer"
            target="_blank"
          >
            policies.google.com/technologies/partner-sites
          </a>
          .
        </p>

        <h2>Cookies</h2>
        <p>
          O jogo não grava cookie próprio. O placar descrito acima fica no
          armazenamento local, não em cookie. Cookies de terceiros podem
          aparecer no player do YouTube e, quando a medição e os anúncios
          estiverem ativos, nos serviços do Google descritos acima.
        </p>

        <h2>Por que esses dados são tratados</h2>
        <ul>
          <li>
            Manter o site no ar e seguro: legítimo interesse, pelos registros
            de hospedagem.
          </li>
          <li>
            Mostrar de novo o recorde neste navegador: o armazenamento local
            só existe para a média dos recordes continuar no menu. O dado não
            sai do aparelho.
          </li>
          <li>
            Mostrar o clipe que você abriu: o player do YouTube só carrega
            nessa ação.
          </li>
          <li>
            Medir o uso e exibir anúncios, quando esses recursos estiverem
            ativos: legítimo interesse em entender o jogo e mantê-lo no ar,
            com a transparência desta página e com as configurações de anúncio
            da sua Conta Google.
          </li>
        </ul>

        <h2>Com quem os dados são compartilhados</h2>
        <p>
          Não vendemos dados. O acesso técnico segue para a Vercel. O clipe
          segue para o YouTube. Medição e anúncios, quando ativos, seguem para
          o Google. Esses fornecedores podem tratar dados fora do Brasil.
        </p>

        <h2>Por quanto tempo</h2>
        <p>
          A rodada em andamento acaba com a aba. O recorde permanece no
          armazenamento local deste navegador até você limpar os dados do
          site. Não há base de usuários neste site. Os registros de acesso
          ficam pelo prazo que a Vercel aplica à hospedagem. Dados no Google
          seguem os prazos da conta Analytics e do AdSense, quando esses
          serviços estiverem ligados.
        </p>

        <h2>Seus direitos</h2>
        <p>
          Você pode pedir confirmação de tratamento, acesso, correção,
          anonimização, eliminação, informação sobre com quem os dados foram
          compartilhados e revisão de decisão automatizada. Este jogo não toma
          decisão automatizada sobre você. O recorde só existe neste
          navegador: limpar os dados do site apaga a única cópia. Escreva para{" "}
          <a href={`mailto:${CONTACT}`}>{CONTACT}</a>. Você também pode
          apresentar reclamação à Autoridade Nacional de Proteção de Dados
          (ANPD).
        </p>

        <h2>Crianças</h2>
        <p>
          O jogo não pede nome, idade nem contato e não é dirigido a menores
          de 13 anos. Se um responsável entender que dados de uma criança
          chegaram até aqui, o e-mail acima serve para pedir a exclusão.
        </p>

        <h2>Alterações</h2>
        <p>
          Quando o texto mudar, a data no topo desta página muda junto. O uso
          do site depois da atualização segue a versão publicada.
        </p>

      </main>
    </div>
  );
}
