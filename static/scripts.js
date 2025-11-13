console.log('scripts cargados');



document.addEventListener('DOMContentLoaded', function(){
  const input = document.getElementById('imagen');
  if (input){
    input.addEventListener('change', function(){
      const file = this.files[0];
      if (!file) return;
      const reader = new FileReader();
      reader.onload = function(e){
        let img = document.getElementById('preview_img');
        if (!img) {
          img = document.createElement('img');
          img.id = 'preview_img';
          img.style.width = '120px';
          img.style.height = '120px';
          img.style.objectFit = 'cover';
          input.parentNode.appendChild(img);
        }
        img.src = e.target.result;
      }
      reader.readAsDataURL(file);
    });
  }
});
