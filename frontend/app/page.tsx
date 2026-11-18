"use client"; 

import { useState } from 'react';

export default function Home() {

  type Jogador = {
    nome: string;
    foto: string;
  };

  const [jogadoresRanqueados, setJogadoresRanqueados] = useState<Jogador[]>([{nome: "1", foto: ""}, {nome: "2", foto: ""}, {nome: "3", foto: ""}, {nome: "4", foto: ""}, {nome: "5", foto: ""}]);
  const jogadoresOpcao: Jogador[] = [
      {nome: "Haaland", foto: "https://media.gq-magazine.co.uk/photos/63bff249380c271f9a8a92a9/master/pass/GQ_FEB_ONLINE_HAALAND_HEADER.jpg"},
     {nome: "Mbappe", foto: "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcQkGdw_tdhLF3HYiUgIX1dIJkLoiOSrSFXMcjw3S0IYZLqbFYLc7Kc292c&s=10"}, 
     {nome: "Messi", foto: "https://media.gqmagazine.fr/photos/6a1071d6157565d92c14c2bd/1:1/w_1600%2Cc_limit/9.jpg"}, 
     {nome: "Neymar", foto: "https://s2-gq.glbimg.com/_Nq_5LxVjWhpQelS_cX1NS8M9t8=/0x0:1920x1080/888x0/smart/filters:strip_icc()/i.s3.glbimg.com/v1/AUTH_71a8fe14ac6d40bd993eb59f7203fe6f/internal_photos/bs/2025/F/X/BcHuSTQ7aDPKbY5jewuQ/neymar-jr-replay.jpg"}, 
     {nome: "Ronaldo", foto: "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcTrGYyQKJ3AXFfWJ1-SHlYmoFqIGqDwFC5ayevVnouT1Xyt8TIcLP4wThM&s=10"}];
  const [posicaoAtual, setPosicaoAtual] = useState(0);

  function handleClick(posicaoClicada: number) {
    if (posicaoAtual < jogadoresOpcao.length ) {
      const novoJogadoresRanqueados = [...jogadoresRanqueados];
      novoJogadoresRanqueados[posicaoClicada] = jogadoresOpcao[posicaoAtual];
      setJogadoresRanqueados(novoJogadoresRanqueados);
      setPosicaoAtual (posicaoAtual+1)
    }
    else{
      window.location.href = ""
    }
  }

  return (
    <div>
      <div className="grid grid-cols-5 gap-4">
        <div className="border-2 bg-red-400" onClick={() => handleClick(0)}>
          <img src={jogadoresRanqueados[0].foto} alt="jogador" className="h-32 w-32 object-left object-cover"/>
          {jogadoresRanqueados[0].nome}
          </div>
        <div className="border-2 bg-amber-200" onClick={() => handleClick(1)}>
          <img src={jogadoresRanqueados[1].foto} alt="jogador" className="h-32 w-32 object-left object-cover"/>
          {jogadoresRanqueados[1].nome}
        </div>
        <div className="border-2 bg-green-400" onClick={() => handleClick(2)}>
          <img src={jogadoresRanqueados[2].foto} alt="jogador" className="h-32 w-32 object-left object-cover"/>
          {jogadoresRanqueados[2].nome}
        </div>
        <div className="border-2 bg-blue-400" onClick={() => handleClick(3)}>
          <img src={jogadoresRanqueados[3].foto} alt="jogador" className="h-32 w-32 object-left object-cover"/>
          {jogadoresRanqueados[3].nome}
        </div>
        <div className="border-2 bg-purple-400" onClick={() => handleClick(4)}>
          <img src={jogadoresRanqueados[4].foto} alt="jogador" className="h-32 w-32 object-left object-cover"/>
          {jogadoresRanqueados[4].nome}
        </div>
      </div>
      <div className={'border-4 bg-orange-400 align-center justify-center flex flex-col items-center ' + (posicaoAtual >= jogadoresOpcao.length ? 'hidden' : '')}>
        <img src={jogadoresOpcao[posicaoAtual]?.foto} alt="jogador" className="h-32 w-32 object-left object-cover"/>
        {jogadoresOpcao[posicaoAtual]?.nome}
        </div>
        <div className={'border-4 bg-orange-400 align-center justify-center flex flex-col items-center ' + (posicaoAtual < jogadoresOpcao.length ? 'hidden' : '')}>
        Parabéns! Você concluiu o ranking!
        </div>
    </div>
  );
}
