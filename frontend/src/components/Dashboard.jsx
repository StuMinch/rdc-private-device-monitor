import React, { useState, useEffect } from 'react';
import axios from 'axios';
import { Smartphone, Monitor, ChevronUp, ChevronDown, ArrowUpDown } from 'lucide-react';

const Dashboard = () => {
    const [statistics, setStatistics] = useState([]);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState(null);
    const [sortConfig, setSortConfig] = useState({ key: 'device_id', direction: 'asc' });

    const fetchData = async () => {
        try {
            const res = await axios.get('/api/statistics');
            setStatistics(res.data);
            setLoading(false);
        } catch (err) {
            console.error(err);
            setError("Failed to fetch data. Check API or Settings.");
            setLoading(false);
        }
    };

    useEffect(() => {
        fetchData();
        const interval = setInterval(fetchData, 60000);
        return () => clearInterval(interval);
    }, []);

    const handleSort = (key) => {
        let direction = 'desc';
        if (sortConfig.key === key && sortConfig.direction === 'desc') {
            direction = 'asc';
        }
        setSortConfig({ key, direction });
    };

    const sortedData = React.useMemo(() => {
        let sortableItems = [...statistics];
        if (sortConfig.key) {
            sortableItems.sort((a, b) => {
                let aValue, bValue;
                if (sortConfig.key === 'device_id') {
                    aValue = a.device_id.toLowerCase();
                    bValue = b.device_id.toLowerCase();
                } else {
                    aValue = a.stats[sortConfig.key] || 0;
                    bValue = b.stats[sortConfig.key] || 0;
                }

                if (aValue < bValue) {
                    return sortConfig.direction === 'asc' ? -1 : 1;
                }
                if (aValue > bValue) {
                    return sortConfig.direction === 'asc' ? 1 : -1;
                }
                return 0;
            });
        }
        return sortableItems;
    }, [statistics, sortConfig]);

    const SortIcon = ({ columnKey }) => {
        if (sortConfig.key !== columnKey) return <ArrowUpDown size={14} className="sort-icon inactive" />;
        return sortConfig.direction === 'asc' ?
            <ChevronUp size={14} className="sort-icon active" /> :
            <ChevronDown size={14} className="sort-icon active" />;
    };

    const columns = [
        { key: 'device_id', label: 'Device Name', className: 'col-device-name' },
        { key: 'AVAILABLE', label: 'Available', className: 'col-stat stat-available' },
        { key: 'IN_USE', label: 'In Use', className: 'col-stat stat-in-use' },
        { key: 'CLEANING', label: 'Cleaning', className: 'col-stat stat-cleaning' },
        { key: 'MAINTENANCE', label: 'Maintenance', className: 'col-stat stat-maintenance' },
        { key: 'REBOOTING', label: 'Rebooting', className: 'col-stat stat-rebooting' },
        { key: 'OFFLINE', label: 'Offline', className: 'col-stat stat-offline' },
    ];

    if (loading) return <div className="loading-state">Loading usage statistics...</div>;
    if (error) return <div className="error-state">{error}</div>;

    return (
        <div className="dashboard-container">
            <div className="dashboard-header">
                <div>
                    <h1 className="page-title">
                        <Smartphone className="icon-primary" />
                        Device Usage Analytics
                    </h1>
                    <p className="page-subtitle">Monitor real-time device state durations</p>
                </div>
                <div className="last-updated">
                    Last updated: {new Date().toLocaleTimeString()}
                </div>
            </div>

            <div className="table-container">
                <div className="table-scroll customized-scrollbar">
                    <table className="data-table">
                        <thead>
                            <tr>
                                {columns.map((col) => (
                                    <th
                                        key={col.key}
                                        scope="col"
                                        className={`table-header ${col.className || ''}`}
                                        onClick={() => handleSort(col.key)}
                                    >
                                        <div className="header-content">
                                            {col.label}
                                            <SortIcon columnKey={col.key} />
                                        </div>
                                    </th>
                                ))}
                            </tr>
                        </thead>
                        <tbody>
                            {sortedData.map((device, idx) => (
                                <tr key={device.descriptor} className="table-row">
                                    <td className="cell-device-name">
                                        <div className="device-name-wrapper">
                                            <span className="device-name-text" title={device.device_id}>{device.device_id}</span>
                                        </div>
                                    </td>
                                    {columns.slice(1).map(col => {
                                        const value = device.stats[col.key] || 0;
                                        return (
                                            <td key={col.key} className={`cell-stat ${col.className}`}>
                                                <div className="stat-content">
                                                    <span className={`stat-value ${value > 0 ? 'active' : 'inactive'}`}>
                                                        {value}
                                                    </span>
                                                    {value > 0 && <span className="stat-unit">min</span>}
                                                </div>
                                                {value > 0 && (
                                                    <div className="progress-bar-bg">
                                                        <div
                                                            className={`progress-bar-fill ${col.key.toLowerCase()}`}
                                                            style={{ width: `${Math.min(value / 60 * 10, 100)}%` }}
                                                        ></div>
                                                    </div>
                                                )}
                                            </td>
                                        );
                                    })}
                                </tr>
                            ))}
                            {sortedData.length === 0 && (
                                <tr>
                                    <td colSpan={columns.length} className="empty-state">
                                        <Monitor className="empty-icon" />
                                        <p>No device data available yet.</p>
                                    </td>
                                </tr>
                            )}
                        </tbody>
                    </table>
                </div>
                <div className="table-footer">
                    <span>{sortedData.length} devices monitored</span>
                    <span>Auto-refreshing every 60s</span>
                </div>
            </div>
        </div>
    );
};

export default Dashboard;
