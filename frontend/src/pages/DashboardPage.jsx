import React from 'react';
import { useAuth } from '../contexts/AuthContext';
import { useNavigate } from 'react-router-dom';
import MainLayout from '../components/Layout/MainLayout';
import './DashboardPage.css';

function DashboardPage() {
    const { user } = useAuth();
    const navigate = useNavigate();

    // Dados simulados para o dashboard
    const upcomingAppointments = [
        { id: 1, patient: 'Maria Silva', date: '2025-06-04', time: '09:00', type: 'Consulta' },
        { id: 2, patient: 'João Santos', date: '2025-06-04', time: '10:30', type: 'Retorno' },
        { id: 3, patient: 'Ana Oliveira', date: '2025-06-05', time: '14:00', type: 'Avaliação' }
    ];

    const stats = {
        todayAppointments: 8,
        weekAppointments: 42,
        newPatients: 5,
        completedAppointments: 6
    };

    return (
        <MainLayout>
            <div className="dashboard-container">
                <header className="dashboard-header">
                    <h1>Dashboard</h1>
                    <p className="welcome-message">Bem-vindo(a), {user?.name || 'Usuário'}!</p>
                </header>

                <div className="stats-container">
                    <div className="stat-card">
                        <h3>Consultas Hoje</h3>
                        <p className="stat-value">{stats.todayAppointments}</p>
                    </div>
                    <div className="stat-card">
                        <h3>Consultas na Semana</h3>
                        <p className="stat-value">{stats.weekAppointments}</p>
                    </div>
                    <div className="stat-card">
                        <h3>Novos Pacientes</h3>
                        <p className="stat-value">{stats.newPatients}</p>
                    </div>
                    <div className="stat-card">
                        <h3>Consultas Realizadas</h3>
                        <p className="stat-value">{stats.completedAppointments}</p>
                    </div>
                </div>

                <section className="upcoming-appointments">
                    <div className="section-header">
                        <h2>Próximas Consultas</h2>
                        <button className="view-all-btn" onClick={() => navigate('/scheduling')}>
                            Ver Todas
                        </button>
                    </div>
                    
                    <div className="appointments-list">
                        <table>
                            <thead>
                                <tr>
                                    <th>Paciente</th>
                                    <th>Data</th>
                                    <th>Horário</th>
                                    <th>Tipo</th>
                                    <th>Ações</th>
                                </tr>
                            </thead>
                            <tbody>
                                {upcomingAppointments.map(appointment => (
                                    <tr key={appointment.id}>
                                        <td>{appointment.patient}</td>
                                        <td>{appointment.date}</td>
                                        <td>{appointment.time}</td>
                                        <td>{appointment.type}</td>
                                        <td>
                                            <button className="action-btn view-btn" onClick={() => navigate(`/scheduling/${appointment.id}`)}>
                                                Ver
                                            </button>
                                        </td>
                                    </tr>
                                ))}
                            </tbody>
                        </table>
                    </div>
                </section>

                <div className="dashboard-grid">
                    <section className="quick-actions">
                        <h2>Ações Rápidas</h2>
                        <div className="action-buttons">
                            <button onClick={() => navigate('/scheduling/new')}>Nova Consulta</button>
                            <button onClick={() => navigate('/patients/new')}>Novo Paciente</button>
                            <button onClick={() => navigate('/reports')}>Gerar Relatório</button>
                        </div>
                    </section>

                    <section className="recent-activity">
                        <h2>Atividades Recentes</h2>
                        <ul className="activity-list">
                            <li>
                                <span className="activity-time">10:30</span>
                                <span className="activity-text">Consulta concluída com <strong>Pedro Almeida</strong></span>
                            </li>
                            <li>
                                <span className="activity-time">09:15</span>
                                <span className="activity-text">Novo prontuário criado para <strong>Carla Souza</strong></span>
                            </li>
                            <li>
                                <span className="activity-time">08:45</span>
                                <span className="activity-text">Consulta reagendada para <strong>Roberto Lima</strong></span>
                            </li>
                        </ul>
                    </section>
                </div>
            </div>
        </MainLayout>
    );
}

export default DashboardPage;
