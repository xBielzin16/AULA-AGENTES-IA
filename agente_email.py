import os
import streamlit as st
from crewai import Agent, Task, Crew, Process, LLM
# SEM "crewai_tools" - Não precisamos dele aqui!

# ---------------------------
# UI (Interface) - MODIFICADO
# ---------------------------
st.header("✉️ Gerador de E-mail Rápido")
st.write("Descreva o que você precisa e o agente escreverá o e-mail.")

# Inputs do usuário
objetivo_email = st.text_area("Objetivo do e-mail", placeholder="Ex.: Marcar uma reunião com o cliente X para a próxima semana para discutir o projeto Y.")
destinatario = st.text_input("Para quem? (Nível de formalidade)", placeholder="Ex.: Meu chefe, um cliente importante, um colega de equipe")
tom = st.text_input("Tom desejado", placeholder="Ex.: Formal, amigável, direto, urgente")

executar = st.button("Gerar E-mail")
api_key = 'CHAVE_API' # Lembre-se de configurar sua chave

if executar:
    if not api_key or not objetivo_email:
        st.error("Por favor, informe a API key e o objetivo do e-mail.")
        st.stop()

    # ---------------------------
    # LLM (Groq) - MANTIDO
    # ---------------------------
    llm = LLM(
        model="groq/llama-3.3-70b-versatile",
        api_key=api_key,
        temperature=0.3
    )

    # ---------------------------
    # Agente - MODIFICADO
    # ---------------------------
    # Redefinimos o agente para ser um especialista em comunicação
    agente_redator = Agent(
        role="Assistente de Comunicação Profissional",
        goal=(
            "Escrever um e-mail claro, eficaz e profissional com base nas instruções do usuário. "
            "O e-mail deve ser adaptado ao {destinatario} e ao {tom} solicitado."
        ),
        backstory=(
            "Você é um especialista em comunicação corporativa e redação. "
            "Sua habilidade é transformar ideias soltas (o {objetivo_email}) em textos "
            "estruturados e polidos, prontos para enviar."
        ),
        llm=llm,
        verbose=False
        # Note: SEM a lista 'tools=[]'. Ele não precisa de ferramentas.
    )

    # ---------------------------
    # Tarefa - MODIFICADA
    # ---------------------------
    # Redefinimos a tarefa para focar na redação do e-mail
    t_escrever_email = Task(
        description=(
            "Escreva um e-mail profissional em PT-BR.\n"
            "INSTRUÇÕES:\n"
            "- Objetivo: {objetivo_email}\n"
            "- Destinatário: {destinatario}\n"
            "- Tom: {tom}\n\n"
            "Estruture o e-mail claramente com uma saudação, o corpo principal "
            "e uma despedida/call-to-action. "
            "Use placeholders como [Nome do Cliente] ou [Seu Nome] onde for apropriado."
        ),
        agent=agente_redator,
        expected_output=(
            "O texto completo do e-mail em Markdown, começando com 'Assunto: ...' "
            "e seguido pelo corpo do e-mail."
        )
    )

    # ---------------------------
    # Orquestração - MODIFICADA
    # ---------------------------
    agents = [agente_redator] # Apenas nosso novo agente
    tasks = [t_escrever_email] # Apenas nossa nova tarefa

    crew = Crew(
        agents=agents,
        tasks=tasks,
        process=Process.sequential,
    )

    # Atualizamos os inputs para bater com a nova tarefa
    resultado = crew.kickoff(inputs={
        "objetivo_email": objetivo_email,
        "destinatario": destinatario or "não informado",
        "tom": tom or "neutro",
    })

    # ---------------------------
    # Exibição - MODIFICADA
    # ---------------------------
    # Removemos as abas e mostramos o resultado direto
    st.subheader("Sugestão de E-mail:")
    st.markdown(resultado)