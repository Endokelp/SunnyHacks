import { useEffect } from 'react';
import { useLocation } from 'react-router-dom';

const ScrollToAnchor = () => {
    const { pathname, hash, key } = useLocation();

    useEffect(() => {
        // If no hash, scroll to top
        if (hash === '') {
            window.scrollTo(0, 0);
        }
        // If hash exists, try to scroll to it
        else {
            // Small timeout to ensure DOM is ready
            setTimeout(() => {
                const id = hash.replace('#', '');
                const element = document.getElementById(id);
                if (element) {
                    element.scrollIntoView({ behavior: 'smooth' });
                }
            }, 100);
        }
    }, [pathname, hash, key]);

    return null;
};

export default ScrollToAnchor;
