import React, { useState, useEffect } from 'react';
import axios from 'axios';
import { Save, Lock, User, Globe } from 'lucide-react';

const Settings = () => {
    const [settings, setSettings] = useState({
        sauce_username: '',
        sauce_access_key: '',
        api_region: 'eu-central-1'
    });
    const [loading, setLoading] = useState(false);
    const [message, setMessage] = useState('');

    useEffect(() => {
        axios.get('/api/settings')
            .then(res => setSettings(prev => ({ ...prev, ...res.data })))
            .catch(console.error);
    }, []);

    const handleChange = (e) => {
        setSettings({ ...settings, [e.target.name]: e.target.value });
    };

    const handleSubmit = async (e) => {
        e.preventDefault();
        setLoading(true);
        try {
            await axios.post('/api/settings', settings);
            setMessage('Settings saved successfully!');
            setTimeout(() => setMessage(''), 3000);
        } catch (err) {
            setMessage('Failed to save settings.');
        } finally {
            setLoading(false);
        }
    };

    return (
        <div className="settings-container">
            <div className="settings-card">
                <h2 className="card-title">
                    <SettingsIcon size={24} /> Settings
                </h2>

                <form onSubmit={handleSubmit}>
                    <div className="form-group">
                        <label className="form-label">
                            <User size={16} /> Sauce Username
                        </label>
                        <input
                            type="text"
                            name="sauce_username"
                            value={settings.sauce_username}
                            onChange={handleChange}
                            className="form-input"
                            placeholder="your-username"
                        />
                    </div>

                    <div className="form-group">
                        <label className="form-label">
                            <Lock size={16} /> Sauce Access Key
                        </label>
                        <input
                            type="password"
                            name="sauce_access_key"
                            value={settings.sauce_access_key}
                            onChange={handleChange}
                            className="form-input"
                            placeholder="••••••••-••••-••••-••••-••••••••••••"
                        />
                    </div>

                    <div className="form-group">
                        <label className="form-label">
                            <Globe size={16} /> API Region
                        </label>
                        <select
                            name="api_region"
                            value={settings.api_region}
                            onChange={handleChange}
                            className="form-select"
                        >
                            <option value="eu-central-1">EU Central 1 (Europe)</option>
                            <option value="us-west-1">US West 1 (United States)</option>
                        </select>
                    </div>

                    <button
                        type="submit"
                        disabled={loading}
                        className="btn-primary"
                    >
                        {loading ? 'Saving...' : <><Save size={18} /> Save Settings</>}
                    </button>

                    {message && (
                        <div className={`message ${message.includes('Success') ? 'success' : 'error'}`}>
                            {message}
                        </div>
                    )}
                </form>
            </div>
        </div>
    );
};
// Helper icon, or import from lucide in main block
import { Settings as SettingsIcon } from 'lucide-react';

export default Settings;
