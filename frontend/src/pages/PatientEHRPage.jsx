import React, { useState, useEffect } from 'react';
import { useParams } from 'react-router-dom';
import MainLayout from '../components/Layout/MainLayout';
import './PatientEHRPage.css';

function PatientEHRPage() {
    const { id } = useParams();
    const [patient, setPatient] = useState(null);
    const [notes, setNotes] = useState([]);
    const [loading, setLoading] = useState(true);
    const [newNote, setNewNote] = useState('');
    const [activeTab, setActiveTab] = useState('notes');

    // Dados simulados para o paciente e prontuário
    const mockPatient = {
        id: parseInt(id),
        name: 'Maria Silva',
        cpf: '123.456.789-00',
        birthdate: '1985-03-15',
        phone: '(11) 98765-4321',
        email: 'maria.silva@email.com',
        address: 'Rua das Flores, 123 - São Paulo/SP',
        bloodType: 'O+',
        allergies: 'Penicilina',
        chronicConditions: 'Hipertensão'
    };

    const mockNotes = [
        { 
            id: 1, 
            date: '2025-06-01', 
            author: 'Dr. João Santos', 
            content: 'Paciente relata dores de cabeça frequentes. Pressão arterial 140/90. Recomendado monitoramento da pressão e retorno em 15 dias.',
            type: 'Consulta'
        },
        { 
            id: 2, 
            date: '2025-05-15', 
            author: 'Dra. Ana Oliveira', 
            content: 'Exames laboratoriais indicam níveis elevados de colesterol. Iniciado tratamento com Sinvastatina 20mg. Orientações nutricionais fornecidas.',
            type: 'Retorno'
        },
        { 
            id: 3, 
            date: '2025-04-20', 
            author: 'Dr. João Santos', 
            content: 'Paciente apresenta melhora dos sintomas anteriores. Mantido tratamento atual. Solicitados novos exames de rotina.',
            type: 'Consulta'
        }
    ];

    // Simula a busca de dados do paciente e prontuário no backend
    useEffect(() => {
        setLoading(true);
        
        // Simulação de chamada à API
        setTimeout(() => {
            setPatient(mockPatient);
            setNotes(mockNotes);
            setLoading(false);
        }, 500);
    }, [id]);

    // Função para formatar a data
    const formatDate = (dateString) => {
        return new Date(dateString).toLocaleDateString('pt-BR');
    };

    // Função para adicionar nova nota
    const handleAddNote = () => {
        if (!newNote.trim()) return;
        
        const newNoteObj = {
            id: notes.length + 1,
            date: new Date().toISOString().split('T')[0],
            author: 'Dr. Usuário Atual',
            content: newNote,
            type: 'Evolução'
        };
        
        setNotes([newNoteObj, ...notes]);
        setNewNote('');
    };

    if (loading) {
        return (
            <MainLayout>
                <div className="loading-container">
                    <p>Carregando dados do paciente...</p>
                </div>
            </MainLayout>
        );
    }

    return (
        <MainLayout>
            <div className="ehr-container">
                <header className="ehr-header">
                    <div className="patient-info">
                        <h1>{patient.name}</h1>
                        <div className="patient-details">
                            <span>CPF: {patient.cpf}</span>
                            <span>Nascimento: {formatDate(patient.birthdate)}</span>
                            <span>Tipo Sanguíneo: {patient.bloodType}</span>
                        </div>
                    </div>
                </header>

                <div className="ehr-tabs">
                    <button 
                        className={`tab-btn ${activeTab === 'notes' ? 'active' : ''}`}
                        onClick={() => setActiveTab('notes')}
                    >
                        Notas Clínicas
                    </button>
                    <button 
                        className={`tab-btn ${activeTab === 'summary' ? 'active' : ''}`}
                        onClick={() => setActiveTab('summary')}
                    >
                        Resumo
                    </button>
                    <button 
                        className={`tab-btn ${activeTab === 'documents' ? 'active' : ''}`}
                        onClick={() => setActiveTab('documents')}
                    >
                        Documentos
                    </button>
                    <button 
                        className={`tab-btn ${activeTab === 'prescriptions' ? 'active' : ''}`}
                        onClick={() => setActiveTab('prescriptions')}
                    >
                        Prescrições
                    </button>
                </div>

                <div className="ehr-content">
                    {activeTab === 'notes' && (
                        <div className="notes-section">
                            <div className="new-note">
                                <h3>Nova Nota Clínica</h3>
                                <textarea
                                    value={newNote}
                                    onChange={(e) => setNewNote(e.target.value)}
                                    placeholder="Digite sua nota clínica aqui..."
                                    rows={4}
                                ></textarea>
                                <button onClick={handleAddNote}>Salvar Nota</button>
                            </div>

                            <div className="notes-list">
                                <h3>Histórico de Notas</h3>
                                {notes.length === 0 ? (
                                    <p className="empty-notes">Nenhuma nota clínica registrada.</p>
                                ) : (
                                    notes.map(note => (
                                        <div key={note.id} className="note-card">
                                            <div className="note-header">
                                                <div className="note-meta">
                                                    <span className="note-date">{formatDate(note.date)}</span>
                                                    <span className="note-type">{note.type}</span>
                                                </div>
                                                <span className="note-author">{note.author}</span>
                                            </div>
                                            <div className="note-content">
                                                {note.content}
                                            </div>
                                        </div>
                                    ))
                                )}
                            </div>
                        </div>
                    )}

                    {activeTab === 'summary' && (
                        <div className="summary-section">
                            <div className="summary-card">
                                <h3>Informações Pessoais</h3>
                                <div className="summary-content">
                                    <div className="summary-item">
                                        <span className="item-label">Nome:</span>
                                        <span className="item-value">{patient.name}</span>
                                    </div>
                                    <div className="summary-item">
                                        <span className="item-label">CPF:</span>
                                        <span className="item-value">{patient.cpf}</span>
                                    </div>
                                    <div className="summary-item">
                                        <span className="item-label">Data de Nascimento:</span>
                                        <span className="item-value">{formatDate(patient.birthdate)}</span>
                                    </div>
                                    <div className="summary-item">
                                        <span className="item-label">Telefone:</span>
                                        <span className="item-value">{patient.phone}</span>
                                    </div>
                                    <div className="summary-item">
                                        <span className="item-label">E-mail:</span>
                                        <span className="item-value">{patient.email}</span>
                                    </div>
                                    <div className="summary-item">
                                        <span className="item-label">Endereço:</span>
                                        <span className="item-value">{patient.address}</span>
                                    </div>
                                </div>
                            </div>

                            <div className="summary-card">
                                <h3>Informações Médicas</h3>
                                <div className="summary-content">
                                    <div className="summary-item">
                                        <span className="item-label">Tipo Sanguíneo:</span>
                                        <span className="item-value">{patient.bloodType}</span>
                                    </div>
                                    <div className="summary-item">
                                        <span className="item-label">Alergias:</span>
                                        <span className="item-value">{patient.allergies || 'Nenhuma registrada'}</span>
                                    </div>
                                    <div className="summary-item">
                                        <span className="item-label">Condições Crônicas:</span>
                                        <span className="item-value">{patient.chronicConditions || 'Nenhuma registrada'}</span>
                                    </div>
                                </div>
                            </div>
                        </div>
                    )}

                    {activeTab === 'documents' && (
                        <div className="documents-section">
                            <p className="placeholder-message">Funcionalidade de documentos em desenvolvimento.</p>
                        </div>
                    )}

                    {activeTab === 'prescriptions' && (
                        <div className="prescriptions-section">
                            <p className="placeholder-message">Funcionalidade de prescrições em desenvolvimento.</p>
                        </div>
                    )}
                </div>
            </div>
        </MainLayout>
    );
}

export default PatientEHRPage;
