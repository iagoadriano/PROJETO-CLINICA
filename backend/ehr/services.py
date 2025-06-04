import os
from django.core.files.storage import FileSystemStorage
from django.conf import settings
from PIL import Image
import io
import magic
import mimetypes
import uuid
from pathlib import Path

class DocumentStorageService:
    """
    Serviço para gerenciamento de armazenamento de documentos.
    """
    
    def __init__(self, storage=None):
        """
        Inicializa o serviço com o storage especificado ou o padrão.
        """
        self.storage = storage or FileSystemStorage()
        self.allowed_mime_types = [
            'application/pdf',
            'image/jpeg', 'image/png', 'image/gif', 'image/tiff',
            'application/msword', 'application/vnd.openxmlformats-officedocument.wordprocessingml.document',
            'application/vnd.ms-excel', 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
            'text/plain',
            'application/zip',
            'audio/mpeg', 'audio/wav',
            'video/mp4',
            'application/dicom'
        ]
    
    def validate_file(self, file):
        """
        Valida o arquivo quanto ao tipo MIME e tamanho.
        Retorna (is_valid, message, detected_mime)
        """
        # Verificar se o arquivo está presente
        if not file:
            return False, "Nenhum arquivo foi enviado.", None
        
        # Verificar o tamanho do arquivo (limite de 50MB)
        max_size = 50 * 1024 * 1024  # 50MB em bytes
        if file.size > max_size:
            return False, f"O arquivo excede o tamanho máximo permitido de 50MB.", None
        
        # Verificar o tipo MIME real do arquivo
        file_content = file.read()
        file.seek(0)  # Resetar o ponteiro do arquivo
        mime = magic.Magic(mime=True)
        detected_mime = mime.from_buffer(file_content)
        
        # Validar tipos de arquivo permitidos
        if detected_mime not in self.allowed_mime_types:
            return False, f"Tipo de arquivo não permitido: {detected_mime}", detected_mime
        
        return True, "Arquivo válido.", detected_mime
    
    def generate_thumbnail(self, file, max_size=(200, 200)):
        """
        Gera uma miniatura para o arquivo, se for uma imagem.
        Retorna o caminho da miniatura ou None.
        """
        # Verificar se é uma imagem
        try:
            img = Image.open(file)
            img.thumbnail(max_size)
            
            # Criar um buffer para a miniatura
            thumb_io = io.BytesIO()
            img.save(thumb_io, format='JPEG')
            thumb_io.seek(0)
            
            # Gerar um nome único para a miniatura
            original_name = Path(file.name).stem
            thumbnail_name = f"thumbnails/{original_name}_{uuid.uuid4().hex}.jpg"
            
            # Salvar a miniatura
            thumbnail_path = self.storage.save(thumbnail_name, thumb_io)
            
            # Resetar o ponteiro do arquivo original
            file.seek(0)
            
            return thumbnail_path
        except Exception as e:
            # Se falhar ao gerar thumbnail, retornar None
            return None
    
    def save_file(self, file, directory='documents'):
        """
        Salva o arquivo no armazenamento e retorna o caminho.
        """
        # Gerar um nome único para o arquivo
        file_ext = Path(file.name).suffix
        unique_filename = f"{directory}/{uuid.uuid4().hex}{file_ext}"
        
        # Salvar o arquivo
        file_path = self.storage.save(unique_filename, file)
        
        return file_path
    
    def get_file_info(self, file_path):
        """
        Retorna informações sobre o arquivo.
        """
        if not self.storage.exists(file_path):
            return None
        
        # Obter o caminho completo do arquivo
        full_path = self.storage.path(file_path)
        
        # Obter o tamanho do arquivo
        size = self.storage.size(file_path)
        
        # Determinar o tipo MIME
        content_type, _ = mimetypes.guess_type(full_path)
        if not content_type:
            # Se não conseguir determinar pelo nome, usar magic
            mime = magic.Magic(mime=True)
            with open(full_path, 'rb') as f:
                content_type = mime.from_buffer(f.read(1024))
        
        # Obter a data de modificação
        modified_time = self.storage.get_modified_time(file_path)
        
        return {
            'path': file_path,
            'full_path': full_path,
            'size': size,
            'content_type': content_type,
            'modified_time': modified_time,
        }
    
    def delete_file(self, file_path):
        """
        Exclui o arquivo do armazenamento.
        """
        if self.storage.exists(file_path):
            self.storage.delete(file_path)
            return True
        return False
