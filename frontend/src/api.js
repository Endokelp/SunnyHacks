import axios from 'axios';

const api = axios.create({
    baseURL: import.meta.env.VITE_API_URL || 'http://localhost:8000/api/v1',
    timeout: 5000,
});

// --- Demo Data with REAL images from the British Library / Wellcome Collection (Public Domain) ---
const DEMO_MARGINALIA = [
    {
        id: 1, folio_id: 101, title: 'Luttrell Psalter', motif_type: 'dragon',
        class_conf: 0.98, origin_place: 'Lincoln, England', date_min: 1325, date_max: 1340,
        crop_path: 'https://upload.wikimedia.org/wikipedia/commons/thumb/7/7e/Luttrell_Psalter_-_Dragon.jpg/440px-Luttrell_Psalter_-_Dragon.jpg',
        folio_number: 'f.193v', ms_id: 'Add_42130',
        image_url: 'https://upload.wikimedia.org/wikipedia/commons/thumb/7/7e/Luttrell_Psalter_-_Dragon.jpg/440px-Luttrell_Psalter_-_Dragon.jpg',
    },
    {
        id: 2, folio_id: 102, title: 'Queen Mary Psalter', motif_type: 'knight',
        class_conf: 0.95, origin_place: 'Westminster, England', date_min: 1310, date_max: 1320,
        crop_path: 'https://upload.wikimedia.org/wikipedia/commons/thumb/0/09/Jousting._Queen_Mary%27s_Psalter.jpg/400px-Jousting._Queen_Mary%27s_Psalter.jpg',
        folio_number: 'f.82v', ms_id: 'Royal_2_B_VII',
        image_url: 'https://upload.wikimedia.org/wikipedia/commons/thumb/0/09/Jousting._Queen_Mary%27s_Psalter.jpg/400px-Jousting._Queen_Mary%27s_Psalter.jpg',
    },
    {
        id: 3, folio_id: 103, title: 'Smithfield Decretals', motif_type: 'knight',
        class_conf: 0.92, origin_place: 'London, England', date_min: 1300, date_max: 1340,
        crop_path: 'https://upload.wikimedia.org/wikipedia/commons/thumb/c/cd/Knight_v_Snail_Smithfield_Decretals.jpg/440px-Knight_v_Snail_Smithfield_Decretals.jpg',
        folio_number: 'f.107r', ms_id: 'Royal_10_E_IV',
        image_url: 'https://upload.wikimedia.org/wikipedia/commons/thumb/c/cd/Knight_v_Snail_Smithfield_Decretals.jpg/440px-Knight_v_Snail_Smithfield_Decretals.jpg',
    },
    {
        id: 4, folio_id: 104, title: 'Gorleston Psalter', motif_type: 'hybrid_creature',
        class_conf: 0.95, origin_place: 'Norwich, England', date_min: 1310, date_max: 1324,
        crop_path: 'https://upload.wikimedia.org/wikipedia/commons/thumb/7/77/Rabbit_funeral_Gorleston_Psalter.jpg/440px-Rabbit_funeral_Gorleston_Psalter.jpg',
        folio_number: 'f.48v', ms_id: 'Add_49622',
        image_url: 'https://upload.wikimedia.org/wikipedia/commons/thumb/7/77/Rabbit_funeral_Gorleston_Psalter.jpg/440px-Rabbit_funeral_Gorleston_Psalter.jpg',
    },
    {
        id: 5, folio_id: 105, title: 'Book of Hours (Maastricht)', motif_type: 'grotesque',
        class_conf: 0.81, origin_place: 'Liège, Belgium', date_min: 1300, date_max: 1325,
        crop_path: 'https://upload.wikimedia.org/wikipedia/commons/thumb/8/8a/Maastricht_Book_of_Hours%2C_BL_Stowe_MS_17_f157r.jpg/440px-Maastricht_Book_of_Hours%2C_BL_Stowe_MS_17_f157r.jpg',
        folio_number: 'f.157r', ms_id: 'Stowe_17',
        image_url: 'https://upload.wikimedia.org/wikipedia/commons/thumb/8/8a/Maastricht_Book_of_Hours%2C_BL_Stowe_MS_17_f157r.jpg/440px-Maastricht_Book_of_Hours%2C_BL_Stowe_MS_17_f157r.jpg',
    },
    {
        id: 6, folio_id: 106, title: 'Macclesfield Psalter', motif_type: 'grotesque',
        class_conf: 0.89, origin_place: 'East Anglia, England', date_min: 1330, date_max: 1340,
        crop_path: 'https://upload.wikimedia.org/wikipedia/commons/thumb/9/9d/Macclesfield_Psalter_-_grotesque.jpg/440px-Macclesfield_Psalter_-_grotesque.jpg',
        folio_number: 'f.22r', ms_id: 'Maccl_Psalter',
        image_url: 'https://upload.wikimedia.org/wikipedia/commons/thumb/9/9d/Macclesfield_Psalter_-_grotesque.jpg/440px-Macclesfield_Psalter_-_grotesque.jpg',
    },
    {
        id: 7, folio_id: 107, title: 'Smithfield Decretals', motif_type: 'knight',
        class_conf: 0.94, origin_place: 'London, England', date_min: 1300, date_max: 1340,
        crop_path: 'https://upload.wikimedia.org/wikipedia/commons/thumb/2/27/Combat_between_a_snail_and_a_knight_Royal_10_E_IV_f107r.jpg/440px-Combat_between_a_snail_and_a_knight_Royal_10_E_IV_f107r.jpg',
        folio_number: 'f.107r', ms_id: 'Royal_10_E_IV',
        image_url: 'https://upload.wikimedia.org/wikipedia/commons/thumb/2/27/Combat_between_a_snail_and_a_knight_Royal_10_E_IV_f107r.jpg/440px-Combat_between_a_snail_and_a_knight_Royal_10_E_IV_f107r.jpg',
    },
    {
        id: 8, folio_id: 108, title: 'Pontifical of Guillaume Durand', motif_type: 'dragon',
        class_conf: 0.96, origin_place: 'Paris, France', date_min: 1320, date_max: 1330,
        crop_path: 'https://upload.wikimedia.org/wikipedia/commons/thumb/1/14/Dragon_Pontifical_of_Guillaume_Durand.jpg/440px-Dragon_Pontifical_of_Guillaume_Durand.jpg',
        folio_number: 'f.2v', ms_id: 'A_123',
        image_url: 'https://upload.wikimedia.org/wikipedia/commons/thumb/1/14/Dragon_Pontifical_of_Guillaume_Durand.jpg/440px-Dragon_Pontifical_of_Guillaume_Durand.jpg',
    },
];

const DEMO_MANUSCRIPTS = [
    { ark_id: 'Add_42130', title: 'Luttrell Psalter', origin_place: 'Lincoln', lat: 53.2307, lon: -0.5406, date_min: 1325, date_max: 1340 },
    { ark_id: 'Royal_2_B_VII', title: 'Queen Mary Psalter', origin_place: 'Westminster', lat: 51.4975, lon: -0.1357, date_min: 1310, date_max: 1320 },
    { ark_id: 'Royal_10_E_IV', title: 'Smithfield Decretals', origin_place: 'London', lat: 51.5074, lon: -0.1278, date_min: 1300, date_max: 1340 },
    { ark_id: 'Add_49622', title: 'Gorleston Psalter', origin_place: 'Norwich', lat: 52.6309, lon: 1.2974, date_min: 1310, date_max: 1324 },
    { ark_id: 'Stowe_17', title: 'Book of Hours (Maastricht)', origin_place: 'Liège', lat: 50.6326, lon: 5.5797, date_min: 1300, date_max: 1325 },
    { ark_id: 'A_123', title: 'Pontifical of Guillaume Durand', origin_place: 'Paris', lat: 48.8566, lon: 2.3522, date_min: 1320, date_max: 1330 },
];

// --- API Functions: Fetch real data from backend ---
export const getMarginalia = async (params = {}) => {
    try {
        const response = await api.get('/marginalia', { params });
        const data = response.data || [];

        // Shuffle results to prevent visual patterns in the grid
        return data.sort(() => Math.random() - 0.5);
    } catch (error) {
        console.error('Error fetching marginalia:', error);
        return [];
    }
};

export const getManuscripts = async () => {
    try {
        const response = await api.get('/manuscripts');
        return response.data || [];
    } catch (error) {
        console.error('Error fetching manuscripts:', error);
        return [];
    }
};

export const getStats = async () => {
    try {
        const response = await api.get('/stats');
        return response.data;
    } catch (error) {
        console.error('Error fetching stats:', error);
        return {};
    }
};

export default api;
