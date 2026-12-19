"use client";
import { useState } from "react";
import { enviarContato } from "@/lib/api";

export default function ContatoForm() {
  const [estado, setEstado] = useState("idle"); // idle|enviando|ok|erro
  const [mensagemErro, setMensagemErro] = useState("");

  async function onSubmit(e) {
    e.preventDefault();
    const fd = new FormData(e.currentTarget);
    const dados = {
      nome: fd.get("nome")?.trim() || null,
      email: fd.get("email")?.trim() || null,
      telefone: fd.get("telefone")?.trim() || null,
      mensagem: fd.get("mensagem")?.trim() || "",
    };
    if (!dados.email && !dados.telefone) {
      setEstado("erro");
      setMensagemErro("Informe pelo menos um meio de contato: e-mail ou telefone.");
      return;
    }
    setEstado("enviando");
    try {
      await enviarContato(dados);
      setEstado("ok");
      e.currentTarget.reset();
    } catch (err) {
      setEstado("erro");
      const d = err.detail;
      const textos = d && typeof d === "object"
        ? Object.values(d).flat().filter((v) => typeof v === "string")
        : [];
      setMensagemErro(textos.join(" ") || "Não conseguimos enviar agora. Tente pelo e-mail contato@missaemteresina.com.br.");
    }
  }

  return (
    <form onSubmit={onSubmit} noValidate={false}>
      {estado === "ok" && (
        <div className="success-box" role="status">
          Mensagem enviada. Obrigado por ajudar a manter os horários atualizados!
        </div>
      )}
      {estado === "erro" && <div className="error-box" role="alert">{mensagemErro}</div>}
      <div className="field">
        <label htmlFor="nome">Seu nome</label>
        <input id="nome" name="nome" autoComplete="name" />
      </div>
      <div className="field">
        <label htmlFor="email">E-mail</label>
        <input id="email" name="email" type="email" autoComplete="email" />
      </div>
      <div className="field">
        <label htmlFor="telefone">Telefone / WhatsApp</label>
        <input id="telefone" name="telefone" type="tel" autoComplete="tel" />
      </div>
      <div className="field">
        <label htmlFor="mensagem">Mensagem *</label>
        <textarea id="mensagem" name="mensagem" rows={6} required
          placeholder="Ex.: A missa de domingo da paróquia X, no bairro Y, mudou para as 19h." />
      </div>
      <button className="btn btn-accent" type="submit" disabled={estado === "enviando"}>
        {estado === "enviando" ? "Enviando…" : "Enviar mensagem"}
      </button>
    </form>
  );
}
