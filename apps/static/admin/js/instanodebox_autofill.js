(function() {
    'use strict';

    function setVal(id, value) {
        var el = document.getElementById(id);
        if (!el || value === undefined || value === null) return;
        el.value = value;
    }

    function setJson(id, value) {
        var el = document.getElementById(id);
        if (!el || value === undefined || value === null) return;
        if (typeof value === 'object') {
            el.value = JSON.stringify(value, null, 2);
        } else {
            el.value = value;
        }
    }

    function setSelect(id, value) {
        var el = document.getElementById(id);
        if (!el || !value) return;
        // For <select> dropdowns, match the option value
        for (var i = 0; i < el.options.length; i++) {
            if (el.options[i].value === value) {
                el.selectedIndex = i;
                break;
            }
        }
    }

    function fillForm(data) {
        // Original fields
        setVal('id_hostname', data.hostname);
        setVal('id_public_ip', data.public_ip);
        setVal('id_private_ip', data.private_ip);
        setVal('id_instance_id', data.instance_id);
        setVal('id_public_key_ssh', data.public_key_ssh);
        setVal('id_private_key_ssh', data.private_key_ssh);
        setVal('id_key_pair_name', data.key_pair_name);
        setVal('id_root_username', data.root_username);
        setVal('id_root_password', data.root_password);
        setVal('id_load_balancer', data.load_balancer);
        setVal('id_ram_gb', data.ram_gb);
        setVal('id_cpu_cores', data.cpu_cores);
        setVal('id_storage_gb', data.storage_gb);
        setVal('id_country', data.country);
        setVal('id_provider_compute_monthly_cost', data.provider_compute_monthly_cost);
        setVal('id_provider_compute_hourly_cost', data.provider_compute_hourly_cost);
        setJson('id_configuration', data.configuration);

        // New fields — auto-populated from source CoreNode
        setJson('id_installation_checklist', data.installation_checklist);
        setJson('id_enabled_features', data.enabled_features);
        setJson('id_vpn_access_details', data.vpn_access_details);
        setJson('id_tunnel_vm', data.tunnel_vm);
        setSelect('id_provider_compute_type', data.provider_compute_type);
        setSelect('id_storage_type', data.storage_type);
        setSelect('id_storage_backup_mode', data.storage_backup_mode);
        setVal('id_storage_backup_address', data.storage_backup_address);
    }

    function fetchAndFill(coreNodeId) {
        if (!coreNodeId) return;
        var url = window.location.pathname.replace(/add\/$|(\d+)\/change\/$/, '')
                  + 'core-node-data/' + coreNodeId + '/';
        fetch(url, {
            headers: { 'X-Requested-With': 'XMLHttpRequest' },
            credentials: 'same-origin'
        })
        .then(function(resp) { return resp.json(); })
        .then(function(data) {
            if (data.error) return;
            fillForm(data);
        });
    }

    document.addEventListener('DOMContentLoaded', function() {
        var select = document.getElementById('id_source_core_node');
        if (!select) return;
        select.addEventListener('change', function() {
            fetchAndFill(this.value);
        });
    });
})();
