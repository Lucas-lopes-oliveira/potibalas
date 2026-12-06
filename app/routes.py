from flask import Blueprint, current_app, render_template, url_for, redirect, request
from .models import Materia, Pergunta, Usuario, db 
import uuid, os
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
from flask import session


main = Blueprint("main", __name__)

# Função para verificar se o usuário é admin
def somente_admin():
    if session.get("usuario_tipo") != "admin":
        return "Acesso negado. Apenas administradores podem acessar esta página.", 403

    
# Função para salvar arquivos
def salvar_arquivo(arquivo, pasta, extensoes_permitidas):

    if not arquivo or not arquivo.filename:
        return None

    nome_original = secure_filename(arquivo.filename)
    extensao = os.path.splitext(nome_original)[1].lower()

    if extensao not in extensoes_permitidas:
        return None

    nome_arquivo = f"{uuid.uuid4().hex}{extensao}"

    caminho_pasta = os.path.join(
        current_app.config["UPLOAD_FOLDER"],
        pasta
    )

    os.makedirs(caminho_pasta, exist_ok=True)

    arquivo.save(os.path.join(caminho_pasta, nome_arquivo))

    if pasta:
        return f"{pasta}/{nome_arquivo}"

    return nome_arquivo

#Homepage 
@main.route("/")
def index():
    pesquisa = request.args.get("q", "").strip()

    consulta = Materia.query

    if pesquisa:
        consulta = consulta.filter(
            db.or_(
                Materia.titulo.ilike(f"%{pesquisa}%"),
                Materia.categoria.ilike(f"%{pesquisa}%"),
                Materia.texto.ilike(f"%{pesquisa}%")
            )
        )

    materias = consulta.all()

    return render_template("index.html", materias=materias)


#Rota dinâmica
@main.route("/materia/<int:id>")
def materia(id):

    materia = Materia.query.get_or_404(id)

    return render_template(
        "materia.html",
        materia=materia
    )

# LISTA MATERIAS
@main.route("/materias")
def listar_materias():
    pesquisa = request.args.get("q", "").strip()

    consulta = Materia.query

    if pesquisa:
        consulta = consulta.filter(
            db.or_(
                Materia.titulo.ilike(f"%{pesquisa}%"),
                Materia.categoria.ilike(f"%{pesquisa}%"),
                Materia.texto.ilike(f"%{pesquisa}%")
            )
        )

    materias = consulta.all()

    return render_template("materias.html", materias=materias)

# CRIAR MATERIA
@main.route("/materias/criar", methods=["GET", "POST"])
def criar_materia():

    acesso = somente_admin()
    if acesso:
        return acesso

    if request.method == "POST":

        titulo = request.form["titulo"]
        categoria = request.form["categoria"]
        texto = request.form["texto"]

        imagem = salvar_arquivo(
            request.files.get("imagem"),
            "",
            {".jpg", ".jpeg", ".png", ".webp"}
        )

        video_upload = request.files.get("video")
        video_link = request.form.get("video_link", "").strip()

        if video_upload and video_upload.filename:
            video = salvar_arquivo(
                video_upload,
                "videos",
                {".mp4", ".webm", ".mov"}
            )
        elif video_link:
            video = video_link
        else:
            video = None

        audio = salvar_arquivo(
            request.files.get("audio"),
            "audios",
            {".mp3", ".wav", ".ogg", ".m4a"}
        )

        legenda_video = request.form.get(
            "legenda_video", ""
        ).strip()

        legenda_audio = request.form.get(
            "legenda_audio", ""
        ).strip()

        nova_materia = Materia(
            titulo=titulo,
            categoria=categoria,
            imagem=imagem,
            video=video,
            legenda_video=legenda_video,
            audio=audio,
            legenda_audio=legenda_audio,
            texto=texto,
            autor_id=session['usuario_id']
        )

        # Cadastrar as 3 perguntas
        for i in range(1, 4):

            pergunta = Pergunta(
                enunciado=request.form[f"pergunta_{i}"],

                alternativa_a=request.form[f"alternativa_a_{i}"],
                alternativa_b=request.form[f"alternativa_b_{i}"],
                alternativa_c=request.form[f"alternativa_c_{i}"],

                correta=request.form[f"correta_{i}"]
            )

            nova_materia.perguntas.append(pergunta)

        db.session.add(nova_materia)
        db.session.commit()

        return redirect(url_for("main.listar_materias"))

    return render_template("cadastrar_materia.html")



# EDITAR MATERIA    

# EDITAR MATERIA
@main.route("/materias/editar/<int:id>", methods=["GET", "POST"])
def editar_materia(id):

    materia = Materia.query.get_or_404(id)

    acesso = somente_admin()
    if acesso:
        return acesso

    if request.method == "POST":

        materia.titulo = request.form["titulo"]
        materia.categoria = request.form["categoria"]
        materia.texto = request.form["texto"]

        materia.legenda_video = request.form.get(
            "legenda_video", ""
        ).strip()

        materia.legenda_audio = request.form.get(
            "legenda_audio", ""
        ).strip()

        # IMAGEM
        imagem = salvar_arquivo(
            request.files.get("imagem"),
            "",
            {".jpg", ".jpeg", ".png", ".webp"}
        )

        if imagem:
            materia.imagem = imagem

        # VÍDEO
        video_upload = request.files.get("video")
        video_link = request.form.get("video_link", "").strip()

        if video_upload and video_upload.filename:

            video = salvar_arquivo(
                video_upload,
                "videos",
                {".mp4", ".webm", ".mov"}
            )

            if video:
                materia.video = video

        elif video_link:
            materia.video = video_link

        # ÁUDIO
        audio = salvar_arquivo(
            request.files.get("audio"),
            "audios",
            {".mp3", ".wav", ".ogg", ".m4a"}
        )

        if audio:
            materia.audio = audio

        # PERGUNTAS
        perguntas = sorted(materia.perguntas, key=lambda p: p.id)

        # Garantir exatamente 3 perguntas
        while len(perguntas) < 3:
            nova_pergunta = Pergunta(
                materia_id=materia.id,
                enunciado="",
                alternativa_a="",
                alternativa_b="",
                alternativa_c="",
                correta="A"
            )

            db.session.add(nova_pergunta)
            perguntas.append(nova_pergunta)

        while len(perguntas) > 3:
            pergunta_excedente = perguntas.pop()
            db.session.delete(pergunta_excedente)

        # Atualizar as 3 perguntas
        for i in range(1, 4):

            pergunta = perguntas[i - 1]

            pergunta.enunciado = request.form[f"pergunta_{i}"]

            pergunta.alternativa_a = request.form[f"alternativa_a_{i}"]
            pergunta.alternativa_b = request.form[f"alternativa_b_{i}"]
            pergunta.alternativa_c = request.form[f"alternativa_c_{i}"]

            pergunta.correta = request.form[f"correta_{i}"]

        db.session.commit()

        return redirect(url_for("main.listar_materias"))

    return render_template(
        "editar_materia.html",
        materia=materia
    )


# EXCLUIR MATERIA
@main.route("/materia/<int:id>/excluir", methods=["POST"])
def excluir_materia(id):

    acesso = somente_admin()
    if acesso:
        return acesso

    materia = Materia.query.get_or_404(id)

    db.session.delete(materia)
    db.session.commit()

    return redirect(url_for("main.listar_materias"))


#listar usuários
@main.route("/usuarios")
def listar_usuarios():

    acesso = somente_admin()
    if acesso:
        return acesso

    usuarios = Usuario.query.all()

    return render_template(
        "usuarios/listar.html",
        usuarios=usuarios
    )

#criar usuário

@main.route("/usuarios/criar", methods=["GET", "POST"])
def criar_usuario():

    erro_email = False

    if request.method == "POST":
        nome = request.form["nome"]
        email = request.form["email"]
        senha = request.form["senha"]

        # Verifica se o e-mail já está cadastrado
        usuario_existente = Usuario.query.filter_by(email=email).first()

        if usuario_existente:
            return render_template(
                "usuarios/cadastrar.html",
                erro_email=True
            )

        senha_hash = generate_password_hash(senha)

        if session.get("usuario_tipo") == "admin":
            tipo = request.form.get("tipo", "usuario")
        else:
            tipo = "usuario"

        novo_usuario = Usuario(
            nome=nome,
            email=email,
            senha=senha_hash,
            tipo=tipo
        )

        db.session.add(novo_usuario)
        db.session.commit()

        if session.get("usuario_tipo") == "admin":
            return redirect(url_for("main.listar_usuarios"))

        return redirect(url_for("main.login"))

    return render_template("usuarios/cadastrar.html")

#editar usuário
@main.route("/usuarios/editar/<int:id>", methods=["GET", "POST"])
def editar_usuario(id):

    usuario = Usuario.query.get_or_404(id)

    acesso = somente_admin()
    if acesso:
        return acesso

    if request.method == "POST":

        usuario.nome = request.form["nome"]
        usuario.email = request.form["email"]
        usuario.tipo = request.form["tipo"]

        if request.form["senha"]:
            usuario.senha = generate_password_hash(
                request.form["senha"]
            )

        db.session.commit()

        return redirect(url_for("main.listar_usuarios"))

    return render_template(
        "usuarios/editar.html",
        usuario=usuario
    )

#excluir usuário
@main.route("/usuarios/excluir/<int:id>")
def excluir_usuario(id):

    acesso = somente_admin()
    if acesso:
        return acesso

    usuario = Usuario.query.get_or_404(id)

    db.session.delete(usuario)
    db.session.commit()

    return redirect(url_for("main.listar_usuarios"))

#login
@main.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        email = request.form["email"]
        senha = request.form["senha"]

        usuario = Usuario.query.filter_by(
            email=email
        ).first()

        if usuario and check_password_hash(
            usuario.senha,
            senha
        ):

            session["usuario_id"] = usuario.id
            session["usuario_tipo"] = usuario.tipo

            return redirect(url_for("main.index"))

        return "E-mail ou senha incorretos"

    return render_template("login.html")

#logout
@main.route("/logout")
def logout():

    session.clear()

    return redirect(url_for("main.index"))

#area do usuário
@main.route("/usuario")
def area_usuario():
    if "usuario_id" not in session:
        return redirect(url_for("main.login"))

    usuario = Usuario.query.get_or_404(session["usuario_id"])
    return render_template("area_usuario.html", usuario=usuario)

#sobre 
@main.route('/sobre')
def sobre():
    return render_template('sobre.html')