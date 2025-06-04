import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import MainLayout from '../components/Layout/MainLayout';
import './SchedulingPage.css';

function SchedulingPage() {
    const navigate = useNavigate();
    const [view, setView] = useState('week'); // 'day', 'week', 'month'
    const [currentDate, setCurrentDate] = useState(new Date());
    
    // Dados simulados para o calendário
    const appointments = [
        { id: 1, patient: 'Maria Silva', date: '2025-06-04', time: '09:00', duration: 60, type: 'Consulta', room: 'Sala 1' },
        { id: 2, patient: 'João Santos', date: '2025-06-04', time: '10:30', duration: 45, type: 'Retorno', room: 'Sala 2' },
        { id: 3, patient: 'Ana Oliveira', date: '2025-06-05', time: '14:00', duration: 90, type: 'Avaliação', room: 'Sala 1' },
        { id: 4, patient: 'Carlos Mendes', date: '2025-06-06', time: '11:00', duration: 60, type: 'Consulta', room: 'Sala 3' }
    ];

    // Função para formatar a data
    const formatDate = (date) => {
        return new Date(date).toLocaleDateString('pt-BR', {
            weekday: 'long',
            year: 'numeric',
            month: 'long',
            day: 'numeric'
        });
    };

    // Função para navegar para a criação de nova consulta
    const handleNewAppointment = () => {
        navigate('/scheduling/new');
    };

    // Função para visualizar detalhes de uma consulta
    const handleViewAppointment = (id) => {
        navigate(`/scheduling/${id}`);
    };

    // Renderiza os dias da semana para a visualização semanal
    const renderWeekDays = () => {
        const days = [];
        const startDate = new Date(currentDate);
        startDate.setDate(startDate.getDate() - startDate.getDay()); // Começa no domingo

        for (let i = 0; i < 7; i++) {
            const day = new Date(startDate);
            day.setDate(startDate.getDate() + i);
            days.push(day);
        }

        return days.map((day, index) => (
            <div key={index} className="calendar-day">
                <div className="day-header">
                    <span className="day-name">{day.toLocaleDateString('pt-BR', { weekday: 'short' })}</span>
                    <span className="day-number">{day.getDate()}</span>
                </div>
                <div className="day-appointments">
                    {appointments
                        .filter(app => new Date(app.date).toDateString() === day.toDateString())
                        .map(appointment => (
                            <div 
                                key={appointment.id} 
                                className="appointment-card"
                                onClick={() => handleViewAppointment(appointment.id)}
                            >
                                <div className="appointment-time">{appointment.time}</div>
                                <div className="appointment-patient">{appointment.patient}</div>
                                <div className="appointment-type">{appointment.type}</div>
                                <div className="appointment-room">{appointment.room}</div>
                            </div>
                        ))
                    }
                </div>
            </div>
        ));
    };

    return (
        <MainLayout>
            <div className="scheduling-container">
                <header className="scheduling-header">
                    <h1>Agendamento</h1>
                    <div className="scheduling-actions">
                        <button className="new-appointment-btn" onClick={handleNewAppointment}>
                            Nova Consulta
                        </button>
                    </div>
                </header>

                <div className="calendar-controls">
                    <div className="date-navigation">
                        <button 
                            className="nav-btn"
                            onClick={() => {
                                const newDate = new Date(currentDate);
                                newDate.setDate(newDate.getDate() - 7);
                                setCurrentDate(newDate);
                            }}
                        >
                            &lt; Anterior
                        </button>
                        <h2 className="current-date">
                            {currentDate.toLocaleDateString('pt-BR', { month: 'long', year: 'numeric' })}
                        </h2>
                        <button 
                            className="nav-btn"
                            onClick={() => {
                                const newDate = new Date(currentDate);
                                newDate.setDate(newDate.getDate() + 7);
                                setCurrentDate(newDate);
                            }}
                        >
                            Próximo &gt;
                        </button>
                    </div>
                    <div className="view-options">
                        <button 
                            className={`view-btn ${view === 'day' ? 'active' : ''}`}
                            onClick={() => setView('day')}
                        >
                            Dia
                        </button>
                        <button 
                            className={`view-btn ${view === 'week' ? 'active' : ''}`}
                            onClick={() => setView('week')}
                        >
                            Semana
                        </button>
                        <button 
                            className={`view-btn ${view === 'month' ? 'active' : ''}`}
                            onClick={() => setView('month')}
                        >
                            Mês
                        </button>
                    </div>
                </div>

                <div className="calendar-container">
                    <div className="week-view">
                        {renderWeekDays()}
                    </div>
                </div>

                <div className="scheduling-filters">
                    <div className="filter-group">
                        <label>Profissional:</label>
                        <select>
                            <option value="all">Todos</option>
                            <option value="1">Dr. Silva</option>
                            <option value="2">Dra. Santos</option>
                        </select>
                    </div>
                    <div className="filter-group">
                        <label>Sala:</label>
                        <select>
                            <option value="all">Todas</option>
                            <option value="1">Sala 1</option>
                            <option value="2">Sala 2</option>
                            <option value="3">Sala 3</option>
                        </select>
                    </div>
                    <div className="filter-group">
                        <label>Tipo:</label>
                        <select>
                            <option value="all">Todos</option>
                            <option value="consulta">Consulta</option>
                            <option value="retorno">Retorno</option>
                            <option value="avaliacao">Avaliação</option>
                        </select>
                    </div>
                </div>
            </div>
        </MainLayout>
    );
}

export default SchedulingPage;
