import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import MainLayout from '../components/Layout/MainLayout';
import './PatientsPage.css';

function PatientsPage() {
    const navigate = useNavigate();
    const [patients, setPatients] = useState([]);
    const [loading, setLoading] = useState(true);
    const [searchTerm, setSearchTerm] = useState('');
    const [currentPage, setCurrentPage] = useState(1);
    const [totalPages, setTotalPages] = useState(1);

    // Dados simulados para a lista de pacientes
    const mockPatients = [
        { id: 1, name: 'Maria Silva', cpf: '123.456.789-00', birthdate: '1985-03-15', phone: '(11) 98765-4321', lastVisit: '2025-05-20' },
        { id: 2, name: 'João Santos', cpf: '987.654.321-00', birthdate: '1990-07-22', phone: '(11) 91234-5678', lastVisit: '2025-05-25' },
        { id: 3, name: 'Ana Oliveira', cpf: '456.789.123-00', birthdate: '1978-11-10', phone: '(11) 95555-9999', lastVisit: '2025-06-01' },
        { id: 4, name: 'Carlos Mendes', cpf: '789.123.456-00', birthdate: '1995-04-05', phone: '(11) 94444-8888', lastVisit: '2025-05-15' },
        { id: 5, name: 'Juliana Costa', cpf: '321.654.987-00', birthdate: '1982-09-30', phone: '(11) 93333-7777', lastVisit: '2025-05-10' },
        { id: 6, name: 'Roberto Almeida', cpf: '654.987.321-00', birthdate: '1970-12-25', phone: '(11) 92222-6666', lastVisit: '2025-05-28' },
        { id: 7, name: 'Fernanda Lima', cpf: '159.753.852-00', birthdate: '1988-06-18', phone: '(11) 91111-5555', lastVisit: '2025-06-02' },
    ];

    // Simula a busca de pacientes no backend
    useEffect(() => {
        setLoading(true);
        
        // Simulação de chamada à API
        setTimeout(() => {
            const filteredPatients = mockPatients.filter(patient => 
                patient.name.toLowerCase().includes(searchTerm.toLowerCase()) ||
                patient.cpf.includes(searchTerm)
            );
            
            setPatients(filteredPatients);
            setTotalPages(Math.ceil(filteredPatients.length / 10));
            setLoading(false);
        }, 500);
    }, [searchTerm, currentPage]);

    // Função para formatar a data
    const formatDate = (dateString) => {
        return new Date(dateString).toLocaleDateString('pt-BR');
    };

    // Função para navegar para a criação de novo paciente
    const handleNewPatient = () => {
        navigate('/patients/new');
    };

    // Função para visualizar detalhes de um paciente
    const handleViewPatient = (id) => {
        navigate(`/patients/${id}`);
    };

    // Função para visualizar o prontuário de um paciente
    const handleViewEHR = (id) => {
        navigate(`/patients/${id}/ehr`);
    };

    return (
        <MainLayout>
            <div className="patients-container">
                <header className="patients-header">
                    <h1>Pacientes</h1>
                    <div className="patients-actions">
                        <button className="new-patient-btn" onClick={handleNewPatient}>
                            Novo Paciente
                        </button>
                    </div>
                </header>

                <div className="patients-search">
                    <input
                        type="text"
                        placeholder="Buscar por nome ou CPF..."
                        value={searchTerm}
                        onChange={(e) => setSearchTerm(e.target.value)}
                        className="search-input"
                    />
                </div>

                <div className="patients-list">
                    {loading ? (
                        <div className="loading-message">Carregando pacientes...</div>
                    ) : patients.length === 0 ? (
                        <div className="empty-message">Nenhum paciente encontrado.</div>
                    ) : (
                        <table className="patients-table">
                            <thead>
                                <tr>
                                    <th>Nome</th>
                                    <th>CPF</th>
                                    <th>Data de Nascimento</th>
                                    <th>Telefone</th>
                                    <th>Última Consulta</th>
                                    <th>Ações</th>
                                </tr>
                            </thead>
                            <tbody>
                                {patients.map(patient => (
                                    <tr key={patient.id}>
                                        <td>{patient.name}</td>
                                        <td>{patient.cpf}</td>
                                        <td>{formatDate(patient.birthdate)}</td>
                                        <td>{patient.phone}</td>
                                        <td>{formatDate(patient.lastVisit)}</td>
                                        <td className="action-buttons">
                                            <button 
                                                className="view-btn"
                                                onClick={() => handleViewPatient(patient.id)}
                                            >
                                                Ver
                                            </button>
                                            <button 
                                                className="ehr-btn"
                                                onClick={() => handleViewEHR(patient.id)}
                                            >
                                                Prontuário
                                            </button>
                                        </td>
                                    </tr>
                                ))}
                            </tbody>
                        </table>
                    )}
                </div>

                {totalPages > 1 && (
                    <div className="pagination">
                        <button 
                            disabled={currentPage === 1}
                            onClick={() => setCurrentPage(prev => Math.max(prev - 1, 1))}
                        >
                            Anterior
                        </button>
                        <span className="page-info">
                            Página {currentPage} de {totalPages}
                        </span>
                        <button 
                            disabled={currentPage === totalPages}
                            onClick={() => setCurrentPage(prev => Math.min(prev + 1, totalPages))}
                        >
                            Próxima
                        </button>
                    </div>
                )}
            </div>
        </MainLayout>
    );
}

export default PatientsPage;
